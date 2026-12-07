/* SPDX-License-Identifier: MIT */
/*
 * clbench CASE [ITERATIONS [LOCAL_X LOCAL_Y]] -- time one OpenCL kernel on the
 * GPU device of the first OpenCL platform.
 *
 * Prints the best device time of the kernel (profiling events) and a checksum
 * of the output, so that two drivers can be compared for speed and for equal
 * results. The kernels are written for this repository; they have the shape of
 * common image and matrix code:
 *
 *   nms    2D image pass with two constant tables as local arrays, 128x1
 *          local size
 *   nmsc   the same pass with the tables as __constant arrays
 *   nms2   the same pass without the tables: the workgroup launch order
 *   gemm   tiled matrix multiply through __local memory, fixed 16x16 local
 *          size: the work-item order inside a workgroup
 *   conv   depthwise KxK convolution, K a kernel argument (the loop passes of
 *          this series do not change its time)
 *   idiv   signed divisions by powers of two, one pass over memory
 *   idiv2  the same in a loop of 64, so that the divisions dominate
 *
 * cc -O2 -o clbench clbench.c -lOpenCL
 */
#define CL_TARGET_OPENCL_VERSION 300
#include <CL/cl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const char *src =
"__kernel void nms(__global const int *dir, __global const float *mag,\n"
"                  __global uchar *out, int w, int h)\n"
"{\n"
"   int x = get_global_id(0), y = get_global_id(1);\n"
"   const int dx[4] = { 1, 1, 0, -1 };\n"
"   const int dy[4] = { 0, 1, 1, 1 };\n"
"   int d = dir[y * w + x] & 3;\n"
"   int x0 = clamp(x + dx[d], 0, w - 1), y0 = clamp(y + dy[d], 0, h - 1);\n"
"   int x1 = clamp(x - dx[d], 0, w - 1), y1 = clamp(y - dy[d], 0, h - 1);\n"
"   float m = mag[y * w + x];\n"
"   out[y * w + x] = (m >= mag[y0 * w + x0] && m > mag[y1 * w + x1]) ? 255 : 0;\n"
"}\n"
"\n"
"__constant int cdx[4] = { 1, 1, 0, -1 };\n"
"__constant int cdy[4] = { 0, 1, 1, 1 };\n"
"__kernel void nmsc(__global const int *dir, __global const float *mag,\n"
"                   __global uchar *out, int w, int h)\n"
"{\n"
"   int x = get_global_id(0), y = get_global_id(1);\n"
"   int d = dir[y * w + x] & 3;\n"
"   int x0 = clamp(x + cdx[d], 0, w - 1), y0 = clamp(y + cdy[d], 0, h - 1);\n"
"   int x1 = clamp(x - cdx[d], 0, w - 1), y1 = clamp(y - cdy[d], 0, h - 1);\n"
"   float m = mag[y * w + x];\n"
"   out[y * w + x] = (m >= mag[y0 * w + x0] && m > mag[y1 * w + x1]) ? 255 : 0;\n"
"}\n"
"\n"
"__kernel void nms2(__global const int *dir, __global const float *mag,\n"
"                   __global uchar *out, int w, int h)\n"
"{\n"
"   int x = get_global_id(0), y = get_global_id(1);\n"
"   int d = dir[y * w + x] & 3;\n"
"   int ox = d == 2 ? 0 : (d == 3 ? -1 : 1), oy = d == 0 ? 0 : 1;\n"
"   int x0 = clamp(x + ox, 0, w - 1), y0 = clamp(y + oy, 0, h - 1);\n"
"   int x1 = clamp(x - ox, 0, w - 1), y1 = clamp(y - oy, 0, h - 1);\n"
"   float m = mag[y * w + x];\n"
"   out[y * w + x] = (m >= mag[y0 * w + x0] && m > mag[y1 * w + x1]) ? 255 : 0;\n"
"}\n"
"\n"
"#define TS 16\n"
"__kernel void gemm(__global const float *a, __global const float *b,\n"
"                   __global float *c, int n)\n"
"{\n"
"   __local float ta[TS * TS], tb[TS * TS];\n"
"   int lx = get_local_id(0), ly = get_local_id(1);\n"
"   int gx = get_global_id(0), gy = get_global_id(1);\n"
"   float acc = 0.0f;\n"
"   for (int t = 0; t < n; t += TS) {\n"
"      ta[ly * TS + lx] = a[gy * n + t + lx];\n"
"      tb[ly * TS + lx] = b[(t + ly) * n + gx];\n"
"      barrier(CLK_LOCAL_MEM_FENCE);\n"
"      for (int k = 0; k < TS; k++)\n"
"         acc += ta[ly * TS + k] * tb[k * TS + lx];\n"
"      barrier(CLK_LOCAL_MEM_FENCE);\n"
"   }\n"
"   c[gy * n + gx] = acc;\n"
"}\n"
"\n"
"__kernel void conv(__global const float *in, __global const float *wt,\n"
"                   __global float *out, int w, int h, int ch, int k)\n"
"{\n"
"   int x = get_global_id(0), y = get_global_id(1), c = get_global_id(2);\n"
"   float acc = 0.0f;\n"
"   for (int j = 0; j < k; j++) {\n"
"      for (int i = 0; i < k; i++) {\n"
"         int sx = min(x + i, w - 1), sy = min(y + j, h - 1);\n"
"         acc += in[(sy * w + sx) * ch + c] * wt[(j * k + i) * ch + c];\n"
"      }\n"
"   }\n"
"   out[(y * w + x) * ch + c] = acc;\n"
"}\n"
"\n"
"__kernel void idiv(__global const int *in, __global int *out, int w)\n"
"{\n"
"   int x = get_global_id(0), y = get_global_id(1);\n"
"   int v = in[y * w + x];\n"
"   out[y * w + x] = v / 2 + v / 8 + v / 64 + (v - 7) / 4096 + (x - y) / 16;\n"
"}\n"
"\n"
"__kernel void idiv2(__global const int *in, __global int *out, int w)\n"
"{\n"
"   int x = get_global_id(0), y = get_global_id(1);\n"
"   int v = in[y * w + x], acc = 0;\n"
"   for (int i = 0; i < 64; i++) {\n"
"      acc += (v + i) / 2 + (v - acc) / 8 + (acc + i) / 64 + (x - i) / 16;\n"
"      v = v / 4 - acc;\n"
"   }\n"
"   out[y * w + x] = acc;\n"
"}\n";

static cl_context ctx;
static cl_command_queue q;

static cl_mem buf(size_t bytes, void *init)
{
   cl_int e;
   cl_mem m = clCreateBuffer(ctx, init ? CL_MEM_READ_WRITE | CL_MEM_COPY_HOST_PTR : CL_MEM_READ_WRITE,
                             bytes, init, &e);
   if (e) {
      fprintf(stderr, "clCreateBuffer: %d\n", e);
      exit(1);
   }
   return m;
}

static unsigned long long sum(cl_mem m, size_t bytes)
{
   unsigned char *p = malloc(bytes);
   unsigned long long s = 0;
   clEnqueueReadBuffer(q, m, CL_TRUE, 0, bytes, p, 0, NULL, NULL);
   for (size_t i = 0; i < bytes; i++)
      s = s * 31 + p[i];
   free(p);
   return s;
}

int main(int argc, char **argv)
{
   const char *name = argc > 1 ? argv[1] : "";
   int iters = argc > 2 && atoi(argv[2]) > 0 ? atoi(argv[2]) : 20;
   cl_platform_id p;
   cl_device_id d;
   cl_int e;

   if (clGetPlatformIDs(1, &p, NULL) || clGetDeviceIDs(p, CL_DEVICE_TYPE_GPU, 1, &d, NULL)) {
      fprintf(stderr, "no OpenCL GPU device\n");
      return 1;
   }
   ctx = clCreateContext(NULL, 1, &d, NULL, NULL, &e);
   q = clCreateCommandQueueWithProperties(
      ctx, d, (cl_queue_properties[]){ CL_QUEUE_PROPERTIES, CL_QUEUE_PROFILING_ENABLE, 0 }, &e);
   cl_program pr = clCreateProgramWithSource(ctx, 1, &src, NULL, &e);
   if (clBuildProgram(pr, 1, &d, "", NULL, NULL)) {
      static char log[65536];
      clGetProgramBuildInfo(pr, d, CL_PROGRAM_BUILD_LOG, sizeof(log), log, NULL);
      fprintf(stderr, "%s\n", log);
      return 1;
   }
   cl_kernel k = clCreateKernel(pr, name, &e);
   if (e) {
      fprintf(stderr, "usage: clbench nms|nmsc|nms2|gemm|conv|idiv|idiv2 [iterations [local_x local_y]]\n");
      return 2;
   }

   size_t g[3] = { 1, 1, 1 }, l[3] = { 1, 1, 1 }, out_bytes;
   cl_uint dims = 2;
   cl_mem out;
   unsigned s = 7;

   if (!strncmp(name, "nms", 3)) {
      int w = 4096, h = 2048, n = w * h;
      int *dir = malloc(n * 4);
      float *mag = malloc(n * 4);
      for (int i = 0; i < n; i++) {
         s = s * 1103515245u + 12345u;
         dir[i] = (s >> 12) & 7;
         mag[i] = (float)((s >> 8) & 0xffff) / 256.0f;
      }
      cl_mem D = buf(n * 4, dir), M = buf(n * 4, mag);
      out = buf(out_bytes = n, NULL);
      clSetKernelArg(k, 0, sizeof(D), &D);
      clSetKernelArg(k, 1, sizeof(M), &M);
      clSetKernelArg(k, 2, sizeof(out), &out);
      clSetKernelArg(k, 3, 4, &w);
      clSetKernelArg(k, 4, 4, &h);
      g[0] = w, g[1] = h, l[0] = 128;
   } else if (!strcmp(name, "gemm")) {
      int n = 1024;
      float *a = malloc(n * n * 4), *b = malloc(n * n * 4);
      for (int i = 0; i < n * n; i++) {
         s = s * 1103515245u + 12345u;
         a[i] = (float)((s >> 8) & 0xff) / 64.0f;
         b[i] = (float)((s >> 16) & 0xff) / 64.0f;
      }
      cl_mem A = buf(n * n * 4, a), B = buf(n * n * 4, b);
      out = buf(out_bytes = n * n * 4, NULL);
      clSetKernelArg(k, 0, sizeof(A), &A);
      clSetKernelArg(k, 1, sizeof(B), &B);
      clSetKernelArg(k, 2, sizeof(out), &out);
      clSetKernelArg(k, 3, 4, &n);
      g[0] = g[1] = n, l[0] = l[1] = 16;
   } else if (!strcmp(name, "conv")) {
      int w = 512, h = 512, ch = 32, ks = 3, n = w * h * ch;
      float *in = malloc(n * 4), *wt = malloc(ks * ks * ch * 4);
      for (int i = 0; i < n; i++) {
         s = s * 1103515245u + 12345u;
         in[i] = (float)((s >> 8) & 0xff) / 64.0f;
      }
      for (int i = 0; i < ks * ks * ch; i++)
         wt[i] = (float)(i % 7) / 8.0f;
      cl_mem I = buf(n * 4, in), W = buf(ks * ks * ch * 4, wt);
      out = buf(out_bytes = n * 4, NULL);
      clSetKernelArg(k, 0, sizeof(I), &I);
      clSetKernelArg(k, 1, sizeof(W), &W);
      clSetKernelArg(k, 2, sizeof(out), &out);
      clSetKernelArg(k, 3, 4, &w);
      clSetKernelArg(k, 4, 4, &h);
      clSetKernelArg(k, 5, 4, &ch);
      clSetKernelArg(k, 6, 4, &ks);
      dims = 3;
      g[0] = w, g[1] = h, g[2] = ch, l[0] = 16, l[1] = 8;
   } else {
      int w = 4096, h = 2048, n = w * h;
      int *in = malloc(n * 4);
      for (int i = 0; i < n; i++) {
         s = s * 1103515245u + 12345u;
         in[i] = (int)s;
      }
      cl_mem I = buf(n * 4, in);
      out = buf(out_bytes = n * 4, NULL);
      clSetKernelArg(k, 0, sizeof(I), &I);
      clSetKernelArg(k, 1, sizeof(out), &out);
      clSetKernelArg(k, 2, 4, &w);
      g[0] = w, g[1] = h, l[0] = 128;
   }

   if (argc > 4 && strcmp(name, "gemm")) {
      l[0] = atoi(argv[3]);
      l[1] = atoi(argv[4]);
   }

   double best = 1e9;
   for (int it = 0; it < iters; it++) {
      cl_event ev;
      cl_ulong t0, t1;
      e = clEnqueueNDRangeKernel(q, k, dims, NULL, g, l, 0, NULL, &ev);
      if (e) {
         fprintf(stderr, "clEnqueueNDRangeKernel: %d\n", e);
         return 1;
      }
      clWaitForEvents(1, &ev);
      clGetEventProfilingInfo(ev, CL_PROFILING_COMMAND_START, 8, &t0, NULL);
      clGetEventProfilingInfo(ev, CL_PROFILING_COMMAND_END, 8, &t1, NULL);
      clReleaseEvent(ev);
      if ((t1 - t0) * 1e-6 < best)
         best = (t1 - t0) * 1e-6;
   }
   printf("%-5s local %zux%zu  best %8.3f ms  sum %016llx\n", name, l[0], l[1], best,
          sum(out, out_bytes));
   return 0;
}
