/* QNX guest only. Reuse the exact controller and parser on a deterministic fixture. */
#define main stream_entry
#include "servo.c"
#undef main
#include <time.h>
#include <sys/utsname.h>
#define N 250
#define PERIOD 4000000LL
static long long ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return (long long)t.tv_sec*1000000000LL + t.tv_nsec;
}
typedef struct {
    long long delay,work;
    const char *status;
    double u[2];
} Sample;
static Sample samples[N];
int main(void) {
    struct utsname id;
    if (uname(&id)<0) return 1;
    printf("uname: %s %s %s %s\n",id.sysname,id.release,id.version,id.machine);
    printf("FB1 %s period_ns=%lld cycles_per_sec=%llu\n",PLATFORM,PERIOD,
           (unsigned long long)SYSPAGE_ENTRY(qtime)->cycles_per_sec);
    fflush(stdout);
    State s={-1,-1,0,1,1};
    long long next=ns()+10*PERIOD;
    int late=0,reject=0;
    for(int i=0;i<N;i++,next+=PERIOD) {
        char buf[160];
        int now=4000*i;
        int old=(i%50==20);
        int dup=(i%50==35);
        snprintf(buf,sizeof(buf),"FB1 %d %d %d %d 1 0 0 0 0 2.1\n",
                 i-dup,now-(old?16000:0),now,now);
        struct timespec ts={next/1000000000LL,next%1000000000LL};
        int err;
        do { err=clock_nanosleep(CLOCK_MONOTONIC,TIMER_ABSTIME,&ts,NULL); } while(err==EINTR);
        if(err){printf("sleep_error=%d\n",err);return 2;}
        Sample *m=&samples[i];
        long long start=ns();
        m->delay=start-next;
        double c0=us();
        State pending=s;
        Frame f={0};
        double ref[2];
        m->status=parse(buf,&f,&s);
        if(!strcmp(m->status,"ok")) step(&pending,&f,m->u,ref);
        m->work=(long long)((us()-c0)*1000);
        if(ns()>next+PERIOD) {
            late++;m->u[0]=m->u[1]=0;
            m->status="deadline";
        } else s=pending;
        reject+=strcmp(m->status,"ok")!=0;
    }
    puts("tick,wake_late_ns,compute_ns,status,u1,u2");
    for(int i=0;i<N;i++){
        Sample *m=&samples[i];
        printf("%d,%lld,%lld,%s,%.7g,%.7g\n",i,m->delay,m->work,m->status,m->u[0],m->u[1]);
    }
    printf("BENCH_DONE samples=%d misses=%d rejected=%d\n",N,late,reject);
    fflush(stdout);
    return 0;
}
