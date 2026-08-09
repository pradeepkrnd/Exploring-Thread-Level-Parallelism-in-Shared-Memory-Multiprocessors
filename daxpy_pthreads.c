#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/time.h>

typedef struct {
    int tid;
    int threads;
    long n;
    double a;
    double *x;
    double *y;
} ThreadArg;

static double now_seconds(void) {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return tv.tv_sec + tv.tv_usec / 1000000.0;
}

void *daxpy_worker(void *arg) {
    ThreadArg *t = (ThreadArg *)arg;
    long chunk = (t->n + t->threads - 1) / t->threads;
    long start = t->tid * chunk;
    long end = start + chunk;
    if (end > t->n) end = t->n;

    for (long i = start; i < end; i++) {
        t->y[i] = t->a * t->x[i] + t->y[i];
    }
    return NULL;
}

int main(int argc, char **argv) {
    int threads = 4;
    long n = 1000000;
    if (argc > 1) threads = atoi(argv[1]);
    if (argc > 2) n = atol(argv[2]);
    if (threads < 1) threads = 1;

    double *x = malloc(sizeof(double) * n);
    double *y = malloc(sizeof(double) * n);
    if (!x || !y) {
        fprintf(stderr, "allocation failed\n");
        return 1;
    }

    for (long i = 0; i < n; i++) {
        x[i] = (double)(i % 100) / 10.0;
        y[i] = 1.0;
    }

    pthread_t *tids = malloc(sizeof(pthread_t) * threads);
    ThreadArg *args = malloc(sizeof(ThreadArg) * threads);
    double start = now_seconds();
    for (int t = 0; t < threads; t++) {
        args[t] = (ThreadArg){t, threads, n, 2.5, x, y};
        pthread_create(&tids[t], NULL, daxpy_worker, &args[t]);
    }
    for (int t = 0; t < threads; t++) pthread_join(tids[t], NULL);
    double elapsed = now_seconds() - start;

    double checksum = 0.0;
    for (long i = 0; i < n; i += n / 10) checksum += y[i];

    printf("DAXPY pthread run complete\n");
    printf("threads=%d\n", threads);
    printf("elements=%ld\n", n);
    printf("elapsed_seconds=%.6f\n", elapsed);
    printf("checksum=%.4f\n", checksum);

    free(tids); free(args); free(x); free(y);
    return 0;
}
