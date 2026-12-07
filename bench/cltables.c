/* SPDX-License-Identifier: MIT */
/*
 * cltables -- check lookup tables in OpenCL kernels against the same code on
 * the CPU. The kernel uses tables in the forms the table-to-select patches
 * handle and in forms they must leave alone (a table that is written to, a
 * table filled element by element).
 *
 * cc -O2 -o cltables cltables.c -lOpenCL
 */
#define CL_TARGET_OPENCL_VERSION 300
#include <CL/cl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define BODY                                                                  \
   const int step[4] = { 1, 1, 0, -1 };                                       \
   const float weight[5] = { 0.5f, 0.25f, 2.0f, -1.0f, 8.0f };                \
   const uchar small[3] = { 7, 200, 31 };                                     \
   int patched[4] = { 3, 5, 7, 9 };                                           \
   int filled[4];                                                             \
   int v = in[i], d = v & 3, acc = 0;                                         \
   patched[(v >> 2) & 3] = v & 0xff;                                          \
   for (int k = 0; k < 4; k++)                                                \
      filled[k] = k * (v & 15);                                               \
   for (int k = 0; k < 6; k++) {                                              \
      const int inner[4] = { 10, -20, 30, -40 };                              \
      acc += inner[(d + k) & 3] * step[(v >> k) & 3];                         \
   }                                                                          \
   acc += step[d] + step[2] + ctab[(v >> 4) & 7] + small[(v >> 7) % 3];       \
   acc += patched[d] + filled[(v >> 9) & 3];                                  \
   out[i] = acc + (int)(weight[(v >> 11) % 5] * 4.0f);

static const char *src =
"__constant int ctab[8] = { 1, -2, 3, -4, 5, -6, 7, -8 };\n"
"__kernel void tables(__global const int *in, __global int *out)\n"
"{\n"
"   int i = get_global_id(0);\n"
"   BODY_SRC\n"
"}\n";

#define STR_(...) #__VA_ARGS__
#define STR(...) STR_(__VA_ARGS__)

typedef unsigned char uchar;
static const int ctab[8] = { 1, -2, 3, -4, 5, -6, 7, -8 };

static void reference(const int *in, int *out, int n)
{
   for (int i = 0; i < n; i++) {
      BODY
   }
}

int main(void)
{
   enum { N = 1 << 16 };
   static int in[N], out[N], ref[N];
   cl_platform_id p;
   cl_device_id d;
   cl_int e;
   unsigned s = 11;

   for (int i = 0; i < N; i++) {
      s = s * 1103515245u + 12345u;
      in[i] = (int)(s >> 8) & 0xfffff;
   }
   reference(in, ref, N);

   if (clGetPlatformIDs(1, &p, NULL) || clGetDeviceIDs(p, CL_DEVICE_TYPE_GPU, 1, &d, NULL)) {
      fprintf(stderr, "no OpenCL GPU device\n");
      return 1;
   }
   cl_context ctx = clCreateContext(NULL, 1, &d, NULL, NULL, &e);
   cl_command_queue q = clCreateCommandQueueWithProperties(ctx, d, NULL, &e);

   static char text[8192];
   const char *body = STR(BODY);
   const char *at = strstr(src, "BODY_SRC");
   snprintf(text, sizeof(text), "%.*s%s%s", (int)(at - src), src, body, at + strlen("BODY_SRC"));
   const char *t = text;
   cl_program pr = clCreateProgramWithSource(ctx, 1, &t, NULL, &e);
   if (clBuildProgram(pr, 1, &d, "", NULL, NULL)) {
      static char log[65536];
      clGetProgramBuildInfo(pr, d, CL_PROGRAM_BUILD_LOG, sizeof(log), log, NULL);
      fprintf(stderr, "%s\n", log);
      return 1;
   }
   cl_kernel k = clCreateKernel(pr, "tables", &e);
   cl_mem I = clCreateBuffer(ctx, CL_MEM_READ_ONLY | CL_MEM_COPY_HOST_PTR, sizeof(in), in, &e);
   cl_mem O = clCreateBuffer(ctx, CL_MEM_READ_WRITE, sizeof(out), NULL, &e);
   clSetKernelArg(k, 0, sizeof(I), &I);
   clSetKernelArg(k, 1, sizeof(O), &O);
   size_t g = N;
   e = clEnqueueNDRangeKernel(q, k, 1, NULL, &g, NULL, 0, NULL, NULL);
   e |= clEnqueueReadBuffer(q, O, CL_TRUE, 0, sizeof(out), out, 0, NULL, NULL);
   if (e) {
      fprintf(stderr, "enqueue: %d\n", e);
      return 1;
   }

   int bad = 0;
   for (int i = 0; i < N; i++) {
      if (out[i] != ref[i] && bad++ < 5)
         fprintf(stderr, "in %#x: got %d, expected %d\n", in[i], out[i], ref[i]);
   }
   printf("%s: %d of %d differ\n", bad ? "FAIL" : "PASS", bad, N);
   return bad != 0;
}
