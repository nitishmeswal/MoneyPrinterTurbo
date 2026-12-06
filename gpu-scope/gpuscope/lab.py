"""Kernel Lab: runs hand-written PTX kernels on the GPU through the raw CUDA Driver API.

No CUDA toolkit, no PyTorch: only nvcuda.dll, which ships with every NVIDIA driver.
The driver JIT-compiles the PTX (virtual ISA) into SASS (real machine code for
your exact chip, sm_120 on Blackwell GeForce) and hands back a compile log with
register counts. Every test returns plain JSON so the UI can draw it.

This module runs in a separate process (``GPUScope.exe --lab <test>``) so a
GPU fault in a test can never take the monitor window down, and the CUDA
context (and its VRAM) is released the moment the test finishes.
"""
from __future__ import annotations

import ctypes as C
import json
import math
import sys
import time

# --------------------------------------------------------------------------- PTX
# One module, many kernels. Target sm_80 + PTX ISA 7.0: the driver upgrades it
# to whatever your GPU is (forward compatibility is a core rule of PTX).
PTX = r"""
.version 7.0
.target sm_80
.address_size 64

// ---------------------------------------------------------------- empty
// Does nothing. Launching it 1000s of times measures pure launch overhead.
.visible .entry k_empty()
{
    ret;
}

// ---------------------------------------------------------------- copy
// Grid-stride float4 copy: each thread moves 16 bytes per step.
// Measures DRAM (GDDR7) bandwidth: bytes read + bytes written / time.
.visible .entry k_copy(.param .u64 p_src, .param .u64 p_dst, .param .u64 p_n)
{
    .reg .pred %p<2>;
    .reg .b32  %r<6>;
    .reg .b64  %rd<12>;
    .reg .f32  %f<4>;
    ld.param.u64 %rd1, [p_src];
    ld.param.u64 %rd2, [p_dst];
    ld.param.u64 %rd3, [p_n];
    cvta.to.global.u64 %rd1, %rd1;
    cvta.to.global.u64 %rd2, %rd2;
    mov.u32 %r1, %ctaid.x;
    mov.u32 %r2, %ntid.x;
    mov.u32 %r3, %tid.x;
    mov.u32 %r4, %nctaid.x;
    mul.wide.u32 %rd4, %r1, %r2;
    cvt.u64.u32  %rd5, %r3;
    add.u64      %rd4, %rd4, %rd5;
    mul.wide.u32 %rd6, %r4, %r2;
COPY_LOOP:
    setp.ge.u64 %p1, %rd4, %rd3;
    @%p1 bra COPY_DONE;
    shl.b64 %rd7, %rd4, 4;
    add.u64 %rd8, %rd1, %rd7;
    add.u64 %rd9, %rd2, %rd7;
    ld.global.v4.f32 {%f0, %f1, %f2, %f3}, [%rd8];
    st.global.v4.f32 [%rd9], {%f0, %f1, %f2, %f3};
    add.u64 %rd4, %rd4, %rd6;
    bra COPY_LOOP;
COPY_DONE:
    ret;
}

// ---------------------------------------------------------------- fma32
// 8 independent FP32 fused-multiply-add chains, unrolled x4 = 32 FMA per loop.
// Every FMA = 2 FLOPs. Measures CUDA-core FP32 throughput.
.visible .entry k_fma32(.param .u64 p_out, .param .u32 p_iters)
{
    .reg .pred %p<2>;
    .reg .b32  %r<8>;
    .reg .b64  %rd<4>;
    .reg .f32  %f<16>;
    ld.param.u64 %rd1, [p_out];
    ld.param.u32 %r1, [p_iters];
    cvta.to.global.u64 %rd1, %rd1;
    mov.u32 %r2, %tid.x;
    cvt.rn.f32.u32 %f8, %r2;
    mul.f32 %f8, %f8, 0f3A83126F;
    add.f32 %f0, %f8, 0f3F800000;
    add.f32 %f1, %f8, 0f40000000;
    add.f32 %f2, %f8, 0f40400000;
    add.f32 %f3, %f8, 0f40800000;
    add.f32 %f4, %f8, 0f40A00000;
    add.f32 %f5, %f8, 0f40C00000;
    add.f32 %f6, %f8, 0f40E00000;
    add.f32 %f7, %f8, 0f41000000;
    mov.f32 %f9,  0f3F7FF972;
    mov.f32 %f10, 0f3A83126F;
    mov.u32 %r3, 0;
FMA_LOOP:
    fma.rn.f32 %f0, %f0, %f9, %f10;
    fma.rn.f32 %f1, %f1, %f9, %f10;
    fma.rn.f32 %f2, %f2, %f9, %f10;
    fma.rn.f32 %f3, %f3, %f9, %f10;
    fma.rn.f32 %f4, %f4, %f9, %f10;
    fma.rn.f32 %f5, %f5, %f9, %f10;
    fma.rn.f32 %f6, %f6, %f9, %f10;
    fma.rn.f32 %f7, %f7, %f9, %f10;
    fma.rn.f32 %f0, %f0, %f9, %f10;
    fma.rn.f32 %f1, %f1, %f9, %f10;
    fma.rn.f32 %f2, %f2, %f9, %f10;
    fma.rn.f32 %f3, %f3, %f9, %f10;
    fma.rn.f32 %f4, %f4, %f9, %f10;
    fma.rn.f32 %f5, %f5, %f9, %f10;
    fma.rn.f32 %f6, %f6, %f9, %f10;
    fma.rn.f32 %f7, %f7, %f9, %f10;
    fma.rn.f32 %f0, %f0, %f9, %f10;
    fma.rn.f32 %f1, %f1, %f9, %f10;
    fma.rn.f32 %f2, %f2, %f9, %f10;
    fma.rn.f32 %f3, %f3, %f9, %f10;
    fma.rn.f32 %f4, %f4, %f9, %f10;
    fma.rn.f32 %f5, %f5, %f9, %f10;
    fma.rn.f32 %f6, %f6, %f9, %f10;
    fma.rn.f32 %f7, %f7, %f9, %f10;
    fma.rn.f32 %f0, %f0, %f9, %f10;
    fma.rn.f32 %f1, %f1, %f9, %f10;
    fma.rn.f32 %f2, %f2, %f9, %f10;
    fma.rn.f32 %f3, %f3, %f9, %f10;
    fma.rn.f32 %f4, %f4, %f9, %f10;
    fma.rn.f32 %f5, %f5, %f9, %f10;
    fma.rn.f32 %f6, %f6, %f9, %f10;
    fma.rn.f32 %f7, %f7, %f9, %f10;
    add.u32 %r3, %r3, 1;
    setp.lt.u32 %p1, %r3, %r1;
    @%p1 bra FMA_LOOP;
    add.f32 %f11, %f0, %f1;
    add.f32 %f11, %f11, %f2;
    add.f32 %f11, %f11, %f3;
    add.f32 %f11, %f11, %f4;
    add.f32 %f11, %f11, %f5;
    add.f32 %f11, %f11, %f6;
    add.f32 %f11, %f11, %f7;
    mov.u32 %r4, %ctaid.x;
    mov.u32 %r5, %ntid.x;
    mad.lo.u32 %r6, %r4, %r5, %r2;
    mul.wide.u32 %rd2, %r6, 4;
    add.u64 %rd3, %rd1, %rd2;
    st.global.f32 [%rd3], %f11;
    ret;
}

// ---------------------------------------------------------------- fma64
// Same idea in FP64. GeForce chips have very few FP64 units, so this is slow
// on purpose: it shows you the FP64:FP32 ratio baked into the silicon.
.visible .entry k_fma64(.param .u64 p_out, .param .u32 p_iters)
{
    .reg .pred %p<2>;
    .reg .b32  %r<8>;
    .reg .b64  %rd<4>;
    .reg .f64  %fd<16>;
    ld.param.u64 %rd1, [p_out];
    ld.param.u32 %r1, [p_iters];
    cvta.to.global.u64 %rd1, %rd1;
    mov.u32 %r2, %tid.x;
    cvt.rn.f64.u32 %fd8, %r2;
    mul.f64 %fd8, %fd8, 0d3F50624DD2F1A9FC;
    add.f64 %fd0, %fd8, 0d3FF0000000000000;
    add.f64 %fd1, %fd8, 0d4000000000000000;
    add.f64 %fd2, %fd8, 0d4008000000000000;
    add.f64 %fd3, %fd8, 0d4010000000000000;
    mov.f64 %fd9,  0d3FEFFF2E48E8A71E;
    mov.f64 %fd10, 0d3F50624DD2F1A9FC;
    mov.u32 %r3, 0;
F64_LOOP:
    fma.rn.f64 %fd0, %fd0, %fd9, %fd10;
    fma.rn.f64 %fd1, %fd1, %fd9, %fd10;
    fma.rn.f64 %fd2, %fd2, %fd9, %fd10;
    fma.rn.f64 %fd3, %fd3, %fd9, %fd10;
    fma.rn.f64 %fd0, %fd0, %fd9, %fd10;
    fma.rn.f64 %fd1, %fd1, %fd9, %fd10;
    fma.rn.f64 %fd2, %fd2, %fd9, %fd10;
    fma.rn.f64 %fd3, %fd3, %fd9, %fd10;
    add.u32 %r3, %r3, 1;
    setp.lt.u32 %p1, %r3, %r1;
    @%p1 bra F64_LOOP;
    add.f64 %fd11, %fd0, %fd1;
    add.f64 %fd11, %fd11, %fd2;
    add.f64 %fd11, %fd11, %fd3;
    mov.u32 %r4, %ctaid.x;
    mov.u32 %r5, %ntid.x;
    mad.lo.u32 %r6, %r4, %r5, %r2;
    mul.wide.u32 %rd2, %r6, 8;
    add.u64 %rd3, %rd1, %rd2;
    st.global.f64 [%rd3], %fd11;
    ret;
}

// ---------------------------------------------------------------- mma (FP32 accumulate)
// Tensor cores. One mma.sync = a whole warp multiplies a 16x16 by 16x8 FP16
// tile and adds into FP32: 16*8*16*2 = 4096 FLOPs per instruction per warp.
// 4 independent accumulators, unrolled x2 = 8 mma per loop.
.visible .entry k_mma_f32acc(.param .u64 p_out, .param .u32 p_iters)
{
    .reg .pred %p<2>;
    .reg .b32  %r<16>;
    .reg .b64  %rd<4>;
    .reg .f32  %f<20>;
    ld.param.u64 %rd1, [p_out];
    ld.param.u32 %r1, [p_iters];
    cvta.to.global.u64 %rd1, %rd1;
    mov.b32 %r2, 0x1C001C00;
    mov.b32 %r3, 0x1C001C00;
    mov.b32 %r4, 0x1C001C00;
    mov.b32 %r5, 0x1C001C00;
    mov.b32 %r6, 0x1C001C00;
    mov.b32 %r7, 0x1C001C00;
    mov.f32 %f0, 0f00000000;  mov.f32 %f1, 0f00000000;  mov.f32 %f2, 0f00000000;  mov.f32 %f3, 0f00000000;
    mov.f32 %f4, 0f00000000;  mov.f32 %f5, 0f00000000;  mov.f32 %f6, 0f00000000;  mov.f32 %f7, 0f00000000;
    mov.f32 %f8, 0f00000000;  mov.f32 %f9, 0f00000000;  mov.f32 %f10, 0f00000000; mov.f32 %f11, 0f00000000;
    mov.f32 %f12, 0f00000000; mov.f32 %f13, 0f00000000; mov.f32 %f14, 0f00000000; mov.f32 %f15, 0f00000000;
    mov.u32 %r8, 0;
MMA32_LOOP:
    mma.sync.aligned.m16n8k16.row.col.f32.f16.f16.f32 {%f0,%f1,%f2,%f3},     {%r2,%r3,%r4,%r5}, {%r6,%r7}, {%f0,%f1,%f2,%f3};
    mma.sync.aligned.m16n8k16.row.col.f32.f16.f16.f32 {%f4,%f5,%f6,%f7},     {%r2,%r3,%r4,%r5}, {%r6,%r7}, {%f4,%f5,%f6,%f7};
    mma.sync.aligned.m16n8k16.row.col.f32.f16.f16.f32 {%f8,%f9,%f10,%f11},   {%r2,%r3,%r4,%r5}, {%r6,%r7}, {%f8,%f9,%f10,%f11};
    mma.sync.aligned.m16n8k16.row.col.f32.f16.f16.f32 {%f12,%f13,%f14,%f15}, {%r2,%r3,%r4,%r5}, {%r6,%r7}, {%f12,%f13,%f14,%f15};
    mma.sync.aligned.m16n8k16.row.col.f32.f16.f16.f32 {%f0,%f1,%f2,%f3},     {%r2,%r3,%r4,%r5}, {%r6,%r7}, {%f0,%f1,%f2,%f3};
    mma.sync.aligned.m16n8k16.row.col.f32.f16.f16.f32 {%f4,%f5,%f6,%f7},     {%r2,%r3,%r4,%r5}, {%r6,%r7}, {%f4,%f5,%f6,%f7};
    mma.sync.aligned.m16n8k16.row.col.f32.f16.f16.f32 {%f8,%f9,%f10,%f11},   {%r2,%r3,%r4,%r5}, {%r6,%r7}, {%f8,%f9,%f10,%f11};
    mma.sync.aligned.m16n8k16.row.col.f32.f16.f16.f32 {%f12,%f13,%f14,%f15}, {%r2,%r3,%r4,%r5}, {%r6,%r7}, {%f12,%f13,%f14,%f15};
    add.u32 %r8, %r8, 1;
    setp.lt.u32 %p1, %r8, %r1;
    @%p1 bra MMA32_LOOP;
    add.f32 %f16, %f0, %f4;
    add.f32 %f16, %f16, %f8;
    add.f32 %f16, %f16, %f12;
    mov.u32 %r9, %ctaid.x;
    mov.u32 %r10, %ntid.x;
    mov.u32 %r11, %tid.x;
    mad.lo.u32 %r12, %r9, %r10, %r11;
    mul.wide.u32 %rd2, %r12, 4;
    add.u64 %rd3, %rd1, %rd2;
    st.global.f32 [%rd3], %f16;
    ret;
}

// ---------------------------------------------------------------- mma (FP16 accumulate)
.visible .entry k_mma_f16acc(.param .u64 p_out, .param .u32 p_iters)
{
    .reg .pred %p<2>;
    .reg .b32  %r<24>;
    .reg .b64  %rd<4>;
    ld.param.u64 %rd1, [p_out];
    ld.param.u32 %r1, [p_iters];
    cvta.to.global.u64 %rd1, %rd1;
    mov.b32 %r2, 0x1C001C00;
    mov.b32 %r3, 0x1C001C00;
    mov.b32 %r4, 0x1C001C00;
    mov.b32 %r5, 0x1C001C00;
    mov.b32 %r6, 0x1C001C00;
    mov.b32 %r7, 0x1C001C00;
    mov.b32 %r10, 0; mov.b32 %r11, 0; mov.b32 %r12, 0; mov.b32 %r13, 0;
    mov.b32 %r14, 0; mov.b32 %r15, 0; mov.b32 %r16, 0; mov.b32 %r17, 0;
    mov.u32 %r8, 0;
MMA16_LOOP:
    mma.sync.aligned.m16n8k16.row.col.f16.f16.f16.f16 {%r10,%r11}, {%r2,%r3,%r4,%r5}, {%r6,%r7}, {%r10,%r11};
    mma.sync.aligned.m16n8k16.row.col.f16.f16.f16.f16 {%r12,%r13}, {%r2,%r3,%r4,%r5}, {%r6,%r7}, {%r12,%r13};
    mma.sync.aligned.m16n8k16.row.col.f16.f16.f16.f16 {%r14,%r15}, {%r2,%r3,%r4,%r5}, {%r6,%r7}, {%r14,%r15};
    mma.sync.aligned.m16n8k16.row.col.f16.f16.f16.f16 {%r16,%r17}, {%r2,%r3,%r4,%r5}, {%r6,%r7}, {%r16,%r17};
    mma.sync.aligned.m16n8k16.row.col.f16.f16.f16.f16 {%r10,%r11}, {%r2,%r3,%r4,%r5}, {%r6,%r7}, {%r10,%r11};
    mma.sync.aligned.m16n8k16.row.col.f16.f16.f16.f16 {%r12,%r13}, {%r2,%r3,%r4,%r5}, {%r6,%r7}, {%r12,%r13};
    mma.sync.aligned.m16n8k16.row.col.f16.f16.f16.f16 {%r14,%r15}, {%r2,%r3,%r4,%r5}, {%r6,%r7}, {%r14,%r15};
    mma.sync.aligned.m16n8k16.row.col.f16.f16.f16.f16 {%r16,%r17}, {%r2,%r3,%r4,%r5}, {%r6,%r7}, {%r16,%r17};
    add.u32 %r8, %r8, 1;
    setp.lt.u32 %p1, %r8, %r1;
    @%p1 bra MMA16_LOOP;
    xor.b32 %r18, %r10, %r12;
    xor.b32 %r18, %r18, %r14;
    xor.b32 %r18, %r18, %r16;
    mov.u32 %r19, %ctaid.x;
    mov.u32 %r20, %ntid.x;
    mov.u32 %r21, %tid.x;
    mad.lo.u32 %r22, %r19, %r20, %r21;
    mul.wide.u32 %rd2, %r22, 4;
    add.u64 %rd3, %rd1, %rd2;
    st.global.u32 [%rd3], %r18;
    ret;
}

// ---------------------------------------------------------------- proof (compute)
// Proof-of-GPU, part 1. Integer maths is exact on every GPU, so the
// coordinator can recompute the answer on its CPU and check it bit for bit.
// x = (gid * 0x9E3779B9) ^ seed; repeat iters: x = x*1664525 + 1013904223; x ^= x >> 13
.visible .entry k_proof(.param .u64 p_out, .param .u32 p_seed, .param .u32 p_iters)
{
    .reg .pred %p<2>;
    .reg .b32  %r<12>;
    .reg .b64  %rd<4>;
    ld.param.u64 %rd1, [p_out];
    cvta.to.global.u64 %rd1, %rd1;
    ld.param.u32 %r1, [p_seed];
    ld.param.u32 %r2, [p_iters];
    mov.u32 %r3, %ctaid.x;
    mov.u32 %r4, %ntid.x;
    mov.u32 %r5, %tid.x;
    mad.lo.u32 %r6, %r3, %r4, %r5;
    mul.lo.u32 %r7, %r6, 0x9E3779B9;
    xor.b32 %r7, %r7, %r1;
    mov.u32 %r8, 0;
PROOF_LOOP:
    mad.lo.u32 %r7, %r7, 1664525, 1013904223;
    shr.u32 %r9, %r7, 13;
    xor.b32 %r7, %r7, %r9;
    add.u32 %r8, %r8, 1;
    setp.lt.u32 %p1, %r8, %r2;
    @%p1 bra PROOF_LOOP;
    mul.wide.u32 %rd2, %r6, 4;
    add.u64 %rd3, %rd1, %rd2;
    st.global.u32 [%rd3], %r7;
    ret;
}

// ---------------------------------------------------------------- proof (memory)
// Proof-of-GPU, part 2: really allocate and write N words of VRAM, then read
// them all back and XOR them together. buf[i] = mix(i ^ seed).
.visible .entry k_fill(.param .u64 p_buf, .param .u64 p_n, .param .u32 p_seed)
{
    .reg .pred %p<2>;
    .reg .b32  %r<12>;
    .reg .b64  %rd<12>;
    ld.param.u64 %rd1, [p_buf];
    cvta.to.global.u64 %rd1, %rd1;
    ld.param.u64 %rd2, [p_n];
    ld.param.u32 %r1, [p_seed];
    mov.u32 %r2, %ctaid.x;
    mov.u32 %r3, %ntid.x;
    mov.u32 %r4, %tid.x;
    mov.u32 %r5, %nctaid.x;
    mul.wide.u32 %rd3, %r2, %r3;
    cvt.u64.u32 %rd4, %r4;
    add.u64 %rd3, %rd3, %rd4;
    mul.wide.u32 %rd5, %r5, %r3;
FILL_LOOP:
    setp.ge.u64 %p1, %rd3, %rd2;
    @%p1 bra FILL_DONE;
    cvt.u32.u64 %r6, %rd3;
    xor.b32 %r6, %r6, %r1;
    mul.lo.u32 %r6, %r6, 0x9E3779B9;
    shr.u32 %r7, %r6, 16;
    xor.b32 %r6, %r6, %r7;
    mul.lo.u32 %r6, %r6, 0x85EBCA6B;
    shr.u32 %r7, %r6, 13;
    xor.b32 %r6, %r6, %r7;
    shl.b64 %rd6, %rd3, 2;
    add.u64 %rd7, %rd1, %rd6;
    st.global.u32 [%rd7], %r6;
    add.u64 %rd3, %rd3, %rd5;
    bra FILL_LOOP;
FILL_DONE:
    ret;
}

.visible .entry k_xor(.param .u64 p_buf, .param .u64 p_n, .param .u64 p_out)
{
    .reg .pred %p<2>;
    .reg .b32  %r<12>;
    .reg .b64  %rd<12>;
    ld.param.u64 %rd1, [p_buf];
    cvta.to.global.u64 %rd1, %rd1;
    ld.param.u64 %rd2, [p_n];
    ld.param.u64 %rd8, [p_out];
    cvta.to.global.u64 %rd8, %rd8;
    mov.u32 %r2, %ctaid.x;
    mov.u32 %r3, %ntid.x;
    mov.u32 %r4, %tid.x;
    mov.u32 %r5, %nctaid.x;
    mul.wide.u32 %rd3, %r2, %r3;
    cvt.u64.u32 %rd4, %r4;
    add.u64 %rd3, %rd3, %rd4;
    mul.wide.u32 %rd5, %r5, %r3;
    mov.u32 %r6, 0;
XOR_LOOP:
    setp.ge.u64 %p1, %rd3, %rd2;
    @%p1 bra XOR_DONE;
    shl.b64 %rd6, %rd3, 2;
    add.u64 %rd7, %rd1, %rd6;
    ld.global.u32 %r7, [%rd7];
    xor.b32 %r6, %r6, %r7;
    add.u64 %rd3, %rd3, %rd5;
    bra XOR_LOOP;
XOR_DONE:
    atom.global.xor.b32 %r8, [%rd8], %r6;
    ret;
}

// ---------------------------------------------------------------- smmap
// Every block spins for p_spin clock cycles, then thread 0 writes down which
// SM it ran on (%smid) and when it started/ended (%globaltimer, ns).
// This shows the hardware block scheduler (GigaThread engine) at work.
.visible .entry k_smmap(.param .u64 p_out, .param .u64 p_spin)
{
    .reg .pred %p<3>;
    .reg .b32  %r<8>;
    .reg .b64  %rd<16>;
    ld.param.u64 %rd1, [p_out];
    ld.param.u64 %rd2, [p_spin];
    cvta.to.global.u64 %rd1, %rd1;
    mov.u32 %r1, %tid.x;
    mov.u64 %rd3, %globaltimer;
    mov.u64 %rd4, %clock64;
SPIN:
    mov.u64 %rd5, %clock64;
    sub.u64 %rd6, %rd5, %rd4;
    setp.lt.u64 %p1, %rd6, %rd2;
    @%p1 bra SPIN;
    setp.ne.u32 %p2, %r1, 0;
    @%p2 bra SM_END;
    mov.u64 %rd7, %globaltimer;
    mov.u32 %r2, %smid;
    mov.u32 %r3, %ctaid.x;
    mul.wide.u32 %rd8, %r3, 32;
    add.u64 %rd9, %rd1, %rd8;
    cvt.u64.u32 %rd10, %r2;
    st.global.u64 [%rd9], %rd10;
    st.global.u64 [%rd9+8], %rd3;
    st.global.u64 [%rd9+16], %rd7;
    mov.u32 %r4, %nsmid;
    cvt.u64.u32 %rd11, %r4;
    st.global.u64 [%rd9+24], %rd11;
SM_END:
    ret;
}

// ---------------------------------------------------------------- chase
// One thread follows a chain of pointers through memory: idx = a[idx].
// Each load depends on the previous one, so time/load = memory latency.
// Small chains fit in L1, medium in L2, big ones go out to GDDR7.
.visible .entry k_chase(.param .u64 p_arr, .param .u32 p_start, .param .u32 p_warm,
                        .param .u32 p_iters, .param .u64 p_out)
{
    .reg .pred %p<3>;
    .reg .b32  %r<10>;
    .reg .b64  %rd<16>;
    ld.param.u64 %rd1, [p_arr];
    cvta.to.global.u64 %rd1, %rd1;
    ld.param.u32 %r1, [p_start];
    ld.param.u32 %r2, [p_warm];
    ld.param.u32 %r3, [p_iters];
    ld.param.u64 %rd2, [p_out];
    cvta.to.global.u64 %rd2, %rd2;
    mov.u32 %r4, 0;
WARM:
    setp.ge.u32 %p1, %r4, %r2;
    @%p1 bra WARM_DONE;
    mul.wide.u32 %rd3, %r1, 4;
    add.u64 %rd4, %rd1, %rd3;
    ld.global.u32 %r1, [%rd4];
    add.u32 %r4, %r4, 1;
    bra WARM;
WARM_DONE:
    mov.u64 %rd5, %clock64;
    mov.u64 %rd6, %globaltimer;
    mov.u32 %r4, 0;
TIMED:
    setp.ge.u32 %p1, %r4, %r3;
    @%p1 bra TIMED_DONE;
    mul.wide.u32 %rd3, %r1, 4;
    add.u64 %rd4, %rd1, %rd3;
    ld.global.u32 %r1, [%rd4];
    add.u32 %r4, %r4, 1;
    bra TIMED;
TIMED_DONE:
    mov.u64 %rd7, %clock64;
    mov.u64 %rd8, %globaltimer;
    sub.u64 %rd9, %rd7, %rd5;
    sub.u64 %rd10, %rd8, %rd6;
    st.global.u64 [%rd2], %rd9;
    st.global.u64 [%rd2+8], %rd10;
    st.global.u32 [%rd2+16], %r1;
    ret;
}
"""

# Split the source into two modules so older GPUs still work:
#   PTX     -> target sm_52 (Maxwell, GTX 900 and newer): every test except Tensor Cores
#   PTX_TC  -> target sm_80 (Ampere, RTX 30 and newer):   the mma.sync Tensor Core kernels
_FULL = PTX
_HDR = ".version 7.0\n.target {}\n.address_size 64\n"
_body = _FULL.index(".address_size 64") + len(".address_size 64")
_tc0 = _FULL.index("// ---------------------------------------------------------------- mma (FP32")
_tc1 = _FULL.index("// ---------------------------------------------------------------- proof (compute)")
PTX = _HDR.format("sm_52") + _FULL[_body:_tc0] + _FULL[_tc1:]
PTX_TC = _HDR.format("sm_80") + _FULL[_tc0:_tc1]

KERNELS = ["k_empty", "k_copy", "k_fma32", "k_fma64", "k_proof", "k_fill", "k_xor", "k_smmap", "k_chase"]
KERNELS_TC = ["k_mma_f32acc", "k_mma_f16acc"]

# ------------------------------------------------------------ device attributes
# CUdevice_attribute enum values from cuda.h (stable across CUDA versions).
DEVICE_ATTRS = {
    1: ("MAX_THREADS_PER_BLOCK", "Most threads one block may have"),
    2: ("MAX_BLOCK_DIM_X", "Max block size in x"),
    3: ("MAX_BLOCK_DIM_Y", "Max block size in y"),
    4: ("MAX_BLOCK_DIM_Z", "Max block size in z"),
    5: ("MAX_GRID_DIM_X", "Max blocks in a grid, x"),
    6: ("MAX_GRID_DIM_Y", "Max blocks in a grid, y"),
    7: ("MAX_GRID_DIM_Z", "Max blocks in a grid, z"),
    8: ("MAX_SHARED_MEMORY_PER_BLOCK", "Shared memory a block gets by default (bytes)"),
    9: ("TOTAL_CONSTANT_MEMORY", "Constant memory (bytes)"),
    10: ("WARP_SIZE", "Threads per warp (they execute in lock-step)"),
    11: ("MAX_PITCH", "Max pitch for 2D memory copies (bytes)"),
    12: ("MAX_REGISTERS_PER_BLOCK", "32-bit registers one block may use"),
    13: ("CLOCK_RATE", "Peak SM clock (kHz)"),
    14: ("TEXTURE_ALIGNMENT", "Texture base address alignment (bytes)"),
    15: ("GPU_OVERLAP", "Can copy and compute at the same time"),
    16: ("MULTIPROCESSOR_COUNT", "Streaming Multiprocessors (SMs) on the chip"),
    17: ("KERNEL_EXEC_TIMEOUT", "Kernels are killed if they run too long (Windows TDR watchdog)"),
    18: ("INTEGRATED", "GPU shares RAM with the CPU (1) or has its own VRAM (0)"),
    19: ("CAN_MAP_HOST_MEMORY", "Can read CPU RAM directly over PCIe"),
    20: ("COMPUTE_MODE", "0 = shared by many processes"),
    31: ("CONCURRENT_KERNELS", "Can run several kernels at once"),
    32: ("ECC_ENABLED", "Error-correcting VRAM enabled"),
    33: ("PCI_BUS_ID", "PCI bus"),
    34: ("PCI_DEVICE_ID", "PCI device slot"),
    35: ("TCC_DRIVER", "Compute-only TCC driver (1) or display WDDM driver (0)"),
    36: ("MEMORY_CLOCK_RATE", "Peak memory clock (kHz)"),
    37: ("GLOBAL_MEMORY_BUS_WIDTH", "Memory bus width (bits)"),
    38: ("L2_CACHE_SIZE", "L2 cache (bytes), shared by every SM"),
    39: ("MAX_THREADS_PER_MULTIPROCESSOR", "Threads that can live on one SM at once"),
    40: ("ASYNC_ENGINE_COUNT", "Copy engines that work while kernels run"),
    41: ("UNIFIED_ADDRESSING", "CPU and GPU pointers share one address space"),
    50: ("PCI_DOMAIN_ID", "PCI domain"),
    75: ("COMPUTE_CAPABILITY_MAJOR", "Compute capability, major"),
    76: ("COMPUTE_CAPABILITY_MINOR", "Compute capability, minor"),
    # IDs below verified against known values on an RTX 5070 (sm_120):
    # 81 = 102400 B shared/SM, 82 = 65536 regs/SM, 87 = 64 (FP32:FP64), 97 = 101376 B opt-in, 106 = 24 blocks/SM
    78: ("STREAM_PRIORITIES_SUPPORTED", "Streams can have priorities"),
    79: ("GLOBAL_L1_CACHE_SUPPORTED", "Global loads can cache in L1"),
    80: ("LOCAL_L1_CACHE_SUPPORTED", "Local (spilled) memory caches in L1"),
    81: ("MAX_SHARED_MEMORY_PER_MULTIPROCESSOR", "Shared memory per SM (bytes)"),
    82: ("MAX_REGISTERS_PER_MULTIPROCESSOR", "Register file per SM (32-bit registers)"),
    83: ("MANAGED_MEMORY", "Unified/managed memory supported"),
    84: ("MULTI_GPU_BOARD", "Part of a multi-GPU board"),
    86: ("HOST_NATIVE_ATOMIC_SUPPORTED", "Atomics work across CPU and GPU"),
    87: ("SINGLE_TO_DOUBLE_PRECISION_PERF_RATIO", "How many times faster FP32 is than FP64"),
    88: ("PAGEABLE_MEMORY_ACCESS", "GPU can read normal (pageable) CPU memory"),
    89: ("CONCURRENT_MANAGED_ACCESS", "CPU and GPU can touch managed memory at once"),
    90: ("COMPUTE_PREEMPTION_SUPPORTED", "GPU can pause a running kernel to run another"),
    95: ("COOPERATIVE_LAUNCH", "Grid-wide sync supported"),
    97: ("MAX_SHARED_MEMORY_PER_BLOCK_OPTIN", "Shared memory a block can opt in to (bytes)"),
    99: ("HOST_REGISTER_SUPPORTED", "Can pin existing CPU memory"),
    102: ("VIRTUAL_MEMORY_MANAGEMENT_SUPPORTED", "Low-level virtual memory APIs"),
    106: ("MAX_BLOCKS_PER_MULTIPROCESSOR", "Blocks that can live on one SM at once"),
    107: ("GENERIC_COMPRESSION_SUPPORTED", "Hardware memory compression"),
    108: ("MAX_PERSISTING_L2_CACHE_SIZE", "L2 that can be reserved for 'persisting' data (bytes)"),
    109: ("MAX_ACCESS_POLICY_WINDOW_SIZE", "Max L2 access-policy window (bytes)"),
    111: ("RESERVED_SHARED_MEMORY_PER_BLOCK", "Shared memory the system reserves per block (bytes)"),
    112: ("SPARSE_CUDA_ARRAY_SUPPORTED", "Sparse (tiled) CUDA arrays"),
    115: ("MEMORY_POOLS_SUPPORTED", "Stream-ordered memory allocator"),
}

FUNC_ATTRS = {0: "max_threads_per_block", 1: "static_shared_bytes", 2: "const_bytes",
              3: "local_bytes_per_thread", 4: "registers_per_thread", 5: "ptx_version",
              6: "binary_version"}


class CudaError(RuntimeError):
    pass


class Cuda:
    """Tiny ctypes wrapper over the CUDA Driver API (nvcuda.dll)."""

    def __init__(self, device_index: int = 0):
        self.lib = C.WinDLL("nvcuda.dll")
        self._sig()
        self.ck(self.lib.cuInit(0), "cuInit")
        self.dev = C.c_int()
        self.ck(self.lib.cuDeviceGet(C.byref(self.dev), device_index), "cuDeviceGet")
        self.ctx = C.c_void_p()
        self.ck(self.lib.cuDevicePrimaryCtxRetain(C.byref(self.ctx), self.dev), "cuDevicePrimaryCtxRetain")
        self.ck(self.lib.cuCtxSetCurrent(self.ctx), "cuCtxSetCurrent")
        self.tensor_cores = False
        self.jit = {}
        self.funcs = {}

    def _sig(self):
        L = self.lib
        L.cuGetErrorName.argtypes = [C.c_int, C.POINTER(C.c_char_p)]
        L.cuMemAlloc_v2.argtypes = [C.POINTER(C.c_uint64), C.c_size_t]
        L.cuMemFree_v2.argtypes = [C.c_uint64]
        L.cuMemcpyHtoD_v2.argtypes = [C.c_uint64, C.c_void_p, C.c_size_t]
        L.cuMemcpyDtoH_v2.argtypes = [C.c_void_p, C.c_uint64, C.c_size_t]
        L.cuMemsetD8_v2.argtypes = [C.c_uint64, C.c_ubyte, C.c_size_t]
        L.cuMemAllocHost_v2.argtypes = [C.POINTER(C.c_void_p), C.c_size_t]
        L.cuMemFreeHost.argtypes = [C.c_void_p]
        L.cuLaunchKernel.argtypes = [C.c_void_p, C.c_uint, C.c_uint, C.c_uint, C.c_uint, C.c_uint,
                                     C.c_uint, C.c_uint, C.c_void_p, C.POINTER(C.c_void_p), C.c_void_p]
        L.cuModuleLoadDataEx.argtypes = [C.POINTER(C.c_void_p), C.c_char_p, C.c_uint,
                                         C.POINTER(C.c_int), C.POINTER(C.c_void_p)]
        L.cuModuleGetFunction.argtypes = [C.POINTER(C.c_void_p), C.c_void_p, C.c_char_p]
        L.cuFuncGetAttribute.argtypes = [C.POINTER(C.c_int), C.c_int, C.c_void_p]
        L.cuOccupancyMaxActiveBlocksPerMultiprocessor.argtypes = [C.POINTER(C.c_int), C.c_void_p, C.c_int, C.c_size_t]
        L.cuEventCreate.argtypes = [C.POINTER(C.c_void_p), C.c_uint]
        L.cuEventRecord.argtypes = [C.c_void_p, C.c_void_p]
        L.cuEventSynchronize.argtypes = [C.c_void_p]
        L.cuEventElapsedTime.argtypes = [C.POINTER(C.c_float), C.c_void_p, C.c_void_p]
        L.cuEventDestroy_v2.argtypes = [C.c_void_p]
        L.cuDeviceGetAttribute.argtypes = [C.POINTER(C.c_int), C.c_int, C.c_int]
        L.cuDeviceGetName.argtypes = [C.c_char_p, C.c_int, C.c_int]
        L.cuDeviceTotalMem_v2.argtypes = [C.POINTER(C.c_size_t), C.c_int]
        L.cuCtxSetCurrent.argtypes = [C.c_void_p]
        L.cuDevicePrimaryCtxRetain.argtypes = [C.POINTER(C.c_void_p), C.c_int]
        L.cuMemGetInfo_v2.argtypes = [C.POINTER(C.c_size_t), C.POINTER(C.c_size_t)]

    def ck(self, res, what):
        if res != 0:
            name = C.c_char_p()
            self.lib.cuGetErrorName(res, C.byref(name))
            raise CudaError(f"{what} failed: {name.value.decode() if name.value else res}")

    # ---------------------------------------------------------- module / JIT
    def load(self):
        jit = self._load_module(PTX, KERNELS)
        self.tensor_cores = (self.attr(75) or 0) >= 8
        if self.tensor_cores:
            jit_tc = self._load_module(PTX_TC, KERNELS_TC)
            jit["jit_ms"] = round(jit["jit_ms"] + jit_tc["jit_ms"], 2)
        self.jit = jit
        return jit

    def _load_module(self, ptx: str, names):
        info = C.create_string_buffer(65536)
        err = C.create_string_buffer(65536)
        # CUjit_option: 2 WALL_TIME, 3 INFO_LOG, 4 INFO_SIZE, 5 ERR_LOG, 6 ERR_SIZE, 12 LOG_VERBOSE
        opts = (C.c_int * 6)(3, 4, 5, 6, 12, 2)
        vals = (C.c_void_p * 6)(C.cast(info, C.c_void_p), C.c_void_p(65536),
                                C.cast(err, C.c_void_p), C.c_void_p(65536), C.c_void_p(1), C.c_void_p(0))
        mod = C.c_void_p()
        t0 = time.perf_counter()
        res = self.lib.cuModuleLoadDataEx(C.byref(mod), ptx.encode(), 6, opts, vals)
        wall = (time.perf_counter() - t0) * 1000
        jit_ms = C.cast(C.pointer(C.c_void_p(vals[5] or 0)), C.POINTER(C.c_float)).contents.value
        jit = {"info_log": info.value.decode(errors="replace"),
               "error_log": err.value.decode(errors="replace"),
               "jit_ms": round(jit_ms if 0 < jit_ms < 1e6 else wall, 2)}
        if res != 0:
            self.ck(res, "cuModuleLoadDataEx (PTX JIT)\n" + jit["error_log"])
        for k in names:
            f = C.c_void_p()
            self.ck(self.lib.cuModuleGetFunction(C.byref(f), mod, k.encode()), f"cuModuleGetFunction({k})")
            self.funcs[k] = f
        return jit

    def func_info(self, name, block=256):
        f = self.funcs[name]
        out = {}
        for a, label in FUNC_ATTRS.items():
            v = C.c_int()
            if self.lib.cuFuncGetAttribute(C.byref(v), a, f) == 0:
                out[label] = v.value
        nb = C.c_int()
        if self.lib.cuOccupancyMaxActiveBlocksPerMultiprocessor(C.byref(nb), f, block, 0) == 0:
            out["blocks_per_sm_at_%d_threads" % block] = nb.value
        return out

    # ---------------------------------------------------------- helpers
    def attr(self, a):
        v = C.c_int()
        return v.value if self.lib.cuDeviceGetAttribute(C.byref(v), a, self.dev) == 0 else None

    def malloc(self, n):
        p = C.c_uint64()
        self.ck(self.lib.cuMemAlloc_v2(C.byref(p), n), f"cuMemAlloc({n})")
        return p.value

    def free(self, p):
        self.lib.cuMemFree_v2(p)

    def event(self):
        e = C.c_void_p()
        self.ck(self.lib.cuEventCreate(C.byref(e), 0), "cuEventCreate")
        return e

    def launch(self, name, grid, block, *args):
        holders = []
        for a in args:
            holders.append(a)
        ptrs = (C.c_void_p * max(1, len(holders)))(*[C.cast(C.pointer(h), C.c_void_p) for h in holders])
        self.ck(self.lib.cuLaunchKernel(self.funcs[name], grid, 1, 1, block, 1, 1, 0, None,
                                        ptrs if holders else None, None), f"launch {name}")

    def timed(self, fn, repeat=1):
        e0, e1 = self.event(), self.event()
        self.ck(self.lib.cuEventRecord(e0, None), "rec")
        for _ in range(repeat):
            fn()
        self.ck(self.lib.cuEventRecord(e1, None), "rec")
        self.ck(self.lib.cuEventSynchronize(e1), "sync")
        ms = C.c_float()
        self.ck(self.lib.cuEventElapsedTime(C.byref(ms), e0, e1), "elapsed")
        self.lib.cuEventDestroy_v2(e0)
        self.lib.cuEventDestroy_v2(e1)
        return ms.value

    def sync(self):
        self.ck(self.lib.cuCtxSynchronize(), "cuCtxSynchronize")


# ============================================================================ tests
def t_device(cu: Cuda, p):
    name = C.create_string_buffer(256)
    cu.lib.cuDeviceGetName(name, 256, cu.dev)
    tot = C.c_size_t()
    cu.lib.cuDeviceTotalMem_v2(C.byref(tot), cu.dev)
    drv = C.c_int()
    cu.lib.cuDriverGetVersion(C.byref(drv))
    free, total = C.c_size_t(), C.c_size_t()
    cu.lib.cuMemGetInfo_v2(C.byref(free), C.byref(total))
    attrs = []
    for k, (n, d) in DEVICE_ATTRS.items():
        attrs.append({"id": k, "name": n, "desc": d, "value": cu.attr(k)})
    return {"name": name.value.decode(), "total_mem": tot.value, "free_mem": free.value,
            "driver_api_version": f"{drv.value // 1000}.{(drv.value % 1000) // 10}",
            "attributes": attrs}


def _derived(cu):
    sms = cu.attr(16)
    cc = (cu.attr(75), cu.attr(76))
    clk_khz = cu.attr(13)
    return sms, cc, clk_khz


def _cuda_bin():
    """Find the CUDA Toolkit's bin folder (only needed for the SASS view)."""
    import glob
    import os
    cands = []
    if os.environ.get("CUDA_PATH"):
        cands.append(os.path.join(os.environ["CUDA_PATH"], "bin"))
    cands += sorted(glob.glob(r"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v*\bin"), reverse=True)
    for c in cands:
        if os.path.exists(os.path.join(c, "ptxas.exe")) and os.path.exists(os.path.join(c, "cuobjdump.exe")):
            return c
    return None


def _sass(ptx: str, sm: str):
    """PTX -> cubin with ptxas, then disassemble with cuobjdump: the real machine code."""
    import os
    import subprocess
    import tempfile
    b = _cuda_bin()
    if not b:
        return None, "CUDA Toolkit not found: install it to see SASS (machine code)."
    nw = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    with tempfile.TemporaryDirectory() as d:
        src, cub = os.path.join(d, "k.ptx"), os.path.join(d, "k.cubin")
        open(src, "w").write(ptx)
        r = subprocess.run([os.path.join(b, "ptxas.exe"), f"-arch={sm}", "-v", "-o", cub, src],
                           capture_output=True, text=True, creationflags=nw)
        if r.returncode != 0:
            return None, (r.stderr or r.stdout)[-3000:]
        s = subprocess.run([os.path.join(b, "cuobjdump.exe"), "-sass", cub], capture_output=True, text=True, creationflags=nw)
        clean = []
        for line in s.stdout.splitlines():
            t = line.strip()
            if not t or (t.startswith("/* 0x") and t.endswith("*/")):
                continue  # drop the raw 128-bit encoding halves
            clean.append(line.split("/* 0x")[0].rstrip() if "/*0" in line else line.rstrip())
        return "\n".join(clean), (r.stdout + r.stderr).strip()  # ptxas -v: registers/spills per kernel


def t_jit(cu: Cuda, p):
    out = {"ptx": PTX + ("\n\n// ======== Tensor Core module (loaded on sm_80+) ========\n" + PTX_TC if cu.tensor_cores else ""),
           "jit": cu.jit, "kernels": {}}
    for k in KERNELS + (KERNELS_TC if cu.tensor_cores else []):
        out["kernels"][k] = cu.func_info(k, 256)
    sm = f"sm_{cu.attr(75)}{cu.attr(76)}"
    sass, log = _sass(PTX, sm)
    if sass and cu.tensor_cores:
        s2, l2 = _sass(PTX_TC, sm)
        sass += "\n" + (s2 or "")
        log = (log or "") + "\n" + (l2 or "")
    out["sass"], out["ptxas_log"], out["sm"] = sass, log, sm
    return out


def t_launch(cu: Cuda, p):
    n = int(p.get("launches", 5000))
    cu.launch("k_empty", 1, 32)
    cu.sync()
    ms = cu.timed(lambda: cu.launch("k_empty", 1, 32), repeat=n)
    t0 = time.perf_counter()
    for _ in range(n):
        cu.launch("k_empty", 1, 32)
    cpu_ms = (time.perf_counter() - t0) * 1000
    cu.sync()
    return {"launches": n, "gpu_us_per_launch": ms * 1000 / n, "cpu_submit_us_per_launch": cpu_ms * 1000 / n,
            "note": "GPU time between back-to-back empty kernels, and how long the CPU spends submitting each one."}


def t_bandwidth(cu: Cuda, p):
    mb = int(p.get("mb", 512))
    nbytes = mb * 2**20
    src, dst = cu.malloc(nbytes), cu.malloc(nbytes)
    try:
        cu.ck(cu.lib.cuMemsetD8_v2(src, 1, nbytes), "memset")
        n4 = C.c_uint64(nbytes // 16)
        sms = cu.attr(16)
        grid, block = sms * 8, 256
        a, b = C.c_uint64(src), C.c_uint64(dst)
        cu.launch("k_copy", grid, block, a, b, n4)
        cu.sync()
        reps = 20
        ms = cu.timed(lambda: cu.launch("k_copy", grid, block, a, b, n4), reps)
        gbs = 2 * nbytes * reps / (ms / 1000) / 1e9
        # theoretical: memory clock kHz * 2 (DDR) * bus bits / 8
        mem_khz, bus = cu.attr(36), cu.attr(37)
        theo = mem_khz * 1e3 * 2 * bus / 8 / 1e9 if mem_khz and bus else None
        return {"buffer_mb": mb, "repeats": reps, "ms": ms, "gb_per_s": gbs,
                "theoretical_gb_per_s": theo, "efficiency": (gbs / theo) if theo else None,
                "grid": grid, "block": block}
    finally:
        cu.free(src)
        cu.free(dst)


def _throughput(cu, kname, flops_per_iter_per_unit, unit, iters, blocks_per_sm=8, block=256, elem=4):
    sms = cu.attr(16)
    grid = sms * blocks_per_sm
    out = cu.malloc(grid * block * elem)
    try:
        po, it = C.c_uint64(out), C.c_uint32(iters)
        cu.launch(kname, grid, block, po, C.c_uint32(max(1, iters // 20)))
        cu.sync()
        ms = cu.timed(lambda: cu.launch(kname, grid, block, po, it), 1)
        units = grid * block if unit == "thread" else grid * block // 32
        flops = units * iters * flops_per_iter_per_unit
        return {"grid": grid, "block": block, "iters": iters, "ms": ms, "tflops": flops / (ms / 1000) / 1e12}
    finally:
        cu.free(out)


def t_compute(cu: Cuda, p):
    sms, cc, clk_khz = _derived(cu)
    cores = sms * 128 if cc[0] >= 8 else None
    peak32 = cores * 2 * clk_khz * 1e3 / 1e12 if cores else None
    r32 = _throughput(cu, "k_fma32", 32 * 2, "thread", int(p.get("iters32", 20000)))
    r64 = _throughput(cu, "k_fma64", 8 * 2, "thread", int(p.get("iters64", 400)), elem=8)
    m32 = m16 = None
    if cu.tensor_cores:
        m32 = _throughput(cu, "k_mma_f32acc", 8 * 4096, "warp", int(p.get("itersmma", 20000)))
        m16 = _throughput(cu, "k_mma_f16acc", 8 * 4096, "warp", int(p.get("itersmma", 20000)))
    return {"sms": sms, "fp32_cores_assumed": cores, "peak_clock_mhz": clk_khz / 1000,
            "fp32_theoretical_tflops": peak32,
            "fp32": r32, "fp64": r64, "tensor_fp16_fp32acc": m32, "tensor_fp16_fp16acc": m16,
            "fp32_to_fp64_ratio": r32["tflops"] / r64["tflops"] if r64["tflops"] else None,
            "device_reported_fp32_fp64_ratio": cu.attr(87)}


def t_smmap(cu: Cuda, p):
    sms = cu.attr(16)
    block = int(p.get("block", 1024))
    waves = int(p.get("waves", 3))
    occ = cu.func_info("k_smmap", block).get("blocks_per_sm_at_%d_threads" % block, 1) or 1
    grid = int(p.get("grid", sms * occ * waves))
    grid = max(1, min(grid, 4096))
    spin = C.c_uint64(int(p.get("spin_cycles", 2_000_000)))
    out = cu.malloc(grid * 32)
    try:
        cu.ck(cu.lib.cuMemsetD8_v2(out, 0, grid * 32), "memset")
        po = C.c_uint64(out)
        ms = cu.timed(lambda: cu.launch("k_smmap", grid, block, po, spin), 1)
        buf = (C.c_uint64 * (grid * 4))()
        cu.ck(cu.lib.cuMemcpyDtoH_v2(C.addressof(buf), out, grid * 32), "DtoH")
        rows = [(buf[i * 4], buf[i * 4 + 1], buf[i * 4 + 2]) for i in range(grid)]
        t0 = min(r[1] for r in rows)
        blocks = [{"b": i, "sm": int(r[0]), "s": (r[1] - t0) / 1000.0, "e": (r[2] - t0) / 1000.0} for i, r in enumerate(rows)]
        return {"grid": grid, "block": block, "sms": sms, "blocks_per_sm": occ, "nsmid": int(buf[3]),
                "kernel_ms": ms, "blocks": blocks,
                "distinct_sms_used": len({b["sm"] for b in blocks})}
    finally:
        cu.free(out)


def t_latency(cu: Cuda, p):
    sizes_kb = p.get("sizes_kb") or [8, 16, 32, 64, 96, 128, 192, 256, 512, 1024, 2048, 4096, 8192,
                                     16384, 24576, 32768, 40960, 49152, 65536, 98304, 131072]
    line = 128
    iters = int(p.get("iters", 20000))
    out = cu.malloc(64)
    res = []
    try:
        for kb in sizes_kb:
            nbytes = kb * 1024
            lines = nbytes // line
            step = int(lines * 0.6180339887) | 1
            while math.gcd(step, lines) != 1:
                step += 2
            buf = bytearray(nbytes)
            mv = memoryview(buf).cast("I")
            per = line // 4
            cur = 0
            for _ in range(lines):
                nxt = (cur + step) % lines
                mv[cur * per] = nxt * per
                cur = nxt
            mv.release()
            d = cu.malloc(nbytes)
            try:
                hb = (C.c_char * nbytes).from_buffer(buf)
                cu.ck(cu.lib.cuMemcpyHtoD_v2(d, C.addressof(hb), nbytes), "HtoD")
                del hb
                warm = min(lines, 400_000)
                cu.launch("k_chase", 1, 1, C.c_uint64(d), C.c_uint32(0), C.c_uint32(warm),
                          C.c_uint32(iters), C.c_uint64(out))
                cu.sync()
                r = (C.c_uint64 * 3)()
                cu.ck(cu.lib.cuMemcpyDtoH_v2(C.addressof(r), out, 24), "DtoH")
                res.append({"kb": kb, "cycles": r[0] / iters, "ns": r[1] / iters})
            finally:
                cu.free(d)
        l2 = cu.attr(38)
        return {"points": res, "l2_bytes": l2, "iters": iters, "line_bytes": line,
                "note": "Each point = one thread chasing a dependent chain of loads. Includes a few cycles of loop overhead per load."}
    finally:
        cu.free(out)


def t_pcie(cu: Cuda, p):
    mb = int(p.get("mb", 256))
    n = mb * 2**20
    d = cu.malloc(n)
    host = C.c_void_p()
    cu.ck(cu.lib.cuMemAllocHost_v2(C.byref(host), n), "cuMemAllocHost")
    pageable = (C.c_char * n)()
    try:
        out = {"mb": mb}
        for label, hp in (("pinned", host.value), ("pageable", C.addressof(pageable))):
            cu.lib.cuMemcpyHtoD_v2(d, hp, n)
            h2d = cu.timed(lambda: cu.ck(cu.lib.cuMemcpyHtoD_v2(d, hp, n), "HtoD"), 3)
            d2h = cu.timed(lambda: cu.ck(cu.lib.cuMemcpyDtoH_v2(hp, d, n), "DtoH"), 3)
            out[label] = {"h2d_gb_s": 3 * n / (h2d / 1000) / 1e9, "d2h_gb_s": 3 * n / (d2h / 1000) / 1e9}
        return out
    finally:
        cu.lib.cuMemFreeHost(host)
        cu.free(d)


def t_sustain(cu: Cuda, p):
    """Full FP32 load for N seconds in ~50 ms kernels (each well under the 2 s
    Windows TDR watchdog). Watch the Overview while it runs: clocks, power,
    temperature and the limiter chips all react."""
    secs = max(3, min(30, int(p.get("seconds", 15))))
    sms = cu.attr(16)
    grid, block, iters = sms * 8, 256, 250_000
    out = cu.malloc(grid * block * 4)
    try:
        po, it = C.c_uint64(out), C.c_uint32(iters)
        flops = grid * block * iters * 64
        series = []
        t_end = time.perf_counter() + secs
        t_start = time.perf_counter()
        while time.perf_counter() < t_end:
            ms = cu.timed(lambda: cu.launch("k_fma32", grid, block, po, it), 1)
            series.append({"t": round(time.perf_counter() - t_start, 3), "tflops": flops / (ms / 1000) / 1e12, "ms": ms})
        return {"seconds": secs, "iters_per_kernel": iters, "samples": series,
                "first_tflops": series[0]["tflops"] if series else None,
                "last_tflops": series[-1]["tflops"] if series else None}
    finally:
        cu.free(out)


PROOF_THREADS = 256 * 256  # fixed, so a verifier knows exactly what was computed


def t_proof(cu: Cuda, p):
    """Proof-of-GPU challenge: compute checksum + VRAM checksum for a server-chosen seed."""
    seed = int(p.get("seed", 12345)) & 0xFFFFFFFF
    iters = max(1, min(100_000, int(p.get("iters", 2000))))
    mem_mb = max(16, min(16384, int(p.get("mem_mb", 512))))
    out = cu.malloc(PROOF_THREADS * 4)
    try:
        po = C.c_uint64(out)
        ms_c = cu.timed(lambda: cu.launch("k_proof", PROOF_THREADS // 256, 256, po, C.c_uint32(seed), C.c_uint32(iters)), 1)
        arr = (C.c_uint32 * PROOF_THREADS)()
        cu.ck(cu.lib.cuMemcpyDtoH_v2(C.addressof(arr), out, PROOF_THREADS * 4), "DtoH")
        cx = 0
        for v in arr:
            cx ^= v
    finally:
        cu.free(out)
    n = mem_mb * 2**20 // 4
    buf = cu.malloc(n * 4)  # fails here if the GPU doesn't really have the VRAM
    acc = cu.malloc(4)
    try:
        cu.ck(cu.lib.cuMemsetD8_v2(acc, 0, 4), "memset")
        sms = cu.attr(16) or 16
        pb, pn = C.c_uint64(buf), C.c_uint64(n)
        ms_f = cu.timed(lambda: cu.launch("k_fill", sms * 8, 256, pb, pn, C.c_uint32(seed)), 1)
        ms_x = cu.timed(lambda: cu.launch("k_xor", sms * 8, 256, pb, pn, C.c_uint64(acc)), 1)
        r = C.c_uint32()
        cu.ck(cu.lib.cuMemcpyDtoH_v2(C.addressof(r), acc, 4), "DtoH")
    finally:
        cu.free(buf)
        cu.free(acc)
    return {"seed": seed, "iters": iters, "threads": PROOF_THREADS, "compute_xor": cx, "compute_ms": ms_c,
            "mem_mb": mem_mb, "mem_words": n, "mem_xor": r.value, "fill_ms": ms_f, "xor_ms": ms_x,
            "mem_gb_s": (2 * n * 4) / ((ms_f + ms_x) / 1000) / 1e9}


def t_workchunks(cu: Cuda, p):
    """A billable, verifiable workload: run proof chunks (seed, seed+1, ...) for N
    seconds and write every chunk's checksum to a file. The coordinator later
    re-computes a few random chunks on its CPU; a host that skipped work gets caught."""
    import struct
    seed = int(p.get("seed", 1)) & 0xFFFFFFFF
    iters = int(p.get("iters", 2000))
    secs = max(1.0, min(1800.0, float(p.get("seconds", 30))))
    path = p["out"]
    out = cu.malloc(PROOF_THREADS * 4)
    acc = cu.malloc(4)
    res = []
    try:
        po, pa, nwords = C.c_uint64(out), C.c_uint64(acc), C.c_uint64(PROOF_THREADS)
        r = C.c_uint32()
        t_end = time.perf_counter() + secs
        while time.perf_counter() < t_end:
            for _ in range(64):  # batch of chunks between clock checks
                s = (seed + len(res)) & 0xFFFFFFFF
                cu.launch("k_proof", PROOF_THREADS // 256, 256, po, C.c_uint32(s), C.c_uint32(iters))
                cu.ck(cu.lib.cuMemsetD8_v2(acc, 0, 4), "memset")
                cu.launch("k_xor", PROOF_THREADS // 256, 256, po, nwords, pa)
                cu.ck(cu.lib.cuMemcpyDtoH_v2(C.addressof(r), acc, 4), "DtoH")
                res.append(r.value)
    finally:
        cu.free(out)
        cu.free(acc)
    with open(path, "wb") as f:
        f.write(struct.pack(f"<{len(res)}I", *res))
    return {"seed": seed, "iters": iters, "chunks": len(res), "seconds": secs, "out": path}


TESTS = {"workchunks": t_workchunks, "proof": t_proof, "sustain": t_sustain, "device": t_device, "jit": t_jit, "launch": t_launch, "bandwidth": t_bandwidth,
         "compute": t_compute, "smmap": t_smmap, "latency": t_latency, "pcie": t_pcie}


def run(test: str, params: dict, device_index: int = 0) -> dict:
    t0 = time.perf_counter()
    try:
        cu = Cuda(device_index)
        jit = cu.load()
        out = TESTS[test](cu, params)
        return {"ok": True, "test": test, "result": out, "jit_ms": jit.get("jit_ms"),
                "wall_ms": (time.perf_counter() - t0) * 1000}
    except Exception as e:  # report, never crash the caller
        return {"ok": False, "test": test, "error": f"{type(e).__name__}: {e}",
                "wall_ms": (time.perf_counter() - t0) * 1000}


def main(argv):
    test = argv[0]
    params = json.loads(argv[1]) if len(argv) > 1 else {}
    dev = int(params.pop("device", 0))
    out = json.dumps(run(test, params, dev))
    if len(argv) > 2:  # windowed .exe has no usable stdout: hand the result back via a file
        with open(argv[2], "w", encoding="utf-8") as f:
            f.write(out)
    elif sys.stdout is not None:
        sys.stdout.write(out)
        sys.stdout.flush()


if __name__ == "__main__":
    main(sys.argv[1:])
