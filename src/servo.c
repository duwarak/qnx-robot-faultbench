/* Simulation only. One process is one generation. No actuator or network driver. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#ifdef _WIN32
#include <windows.h>
static double us(void) {
    LARGE_INTEGER c, hz;
    QueryPerformanceFrequency(&hz);
    QueryPerformanceCounter(&c);
    return 1e6 * (double)c.QuadPart / (double)hz.QuadPart;
}
#define PLATFORM "windows"
#elif defined(__QNXNTO__)
#include <sys/neutrino.h>
#include <sys/syspage.h>
static double us(void) {
    return (double)ClockCycles() * 1e6 / (double)SYSPAGE_ENTRY(qtime)->cycles_per_sec;
}
#define PLATFORM "qnx"
#else
#include <time.h>
static double us(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return 1e6 * t.tv_sec + 1e-3 * t.tv_nsec;
}
#define PLATFORM "posix"
#endif

#ifdef PHANTOM
#define LAST_MODE 3
#else
#define LAST_MODE 1
#endif

typedef struct {
    double seq, obs, apply, now, q[2], v[2], w;
    int adaptive;
} Frame;
typedef struct {
    double last, tick, phase, rate, gain;
} State;
static double clip(double x, double a, double b) { return fmin(b, fmax(a,x)); }

static const char *parse(char *p, Frame *f, const State *s) {
    double a[10];
    if (strncmp(p,"FB1 ",4)) return "format";
    p+=4;
    for (int i=0; i<10; ++i) {
        char *end;
        errno=0;
        a[i]=strtod(p,&end);
        if (end==p || errno || !isfinite(a[i]) ||
            (*end!=' ' && *end!='\n' && *end!='\r')) return "format";
        if (i<5 && (a[i]<0 || a[i]>1e9 || floor(a[i])!=a[i])) return "format";
        p=end;
    }
    if (p[strspn(p," \r\n")] || a[4]>LAST_MODE || a[9]<0.1 || a[9]>6) return "format";
    f->seq=a[0]; f->obs=a[1]; f->apply=a[2]; f->now=a[3];
    f->adaptive=(int)a[4]; f->w=a[9];
    if (f->seq<=s->last || f->now<=s->tick) return "sequence";
    if (f->obs>f->apply || f->apply>f->now) return "future";
    if (f->now-f->obs>8000 || f->now-f->apply>4000) return "expired";
    for (int i=0;i<2;i++) {
        f->q[i]=a[5+i]; f->v[i]=a[7+i];
        if (fabs(f->q[i])>2.6 || fabs(f->v[i])>15) return "range";
    }
    return "ok";
}

/* Joint-space inverse dynamics for two horizontal uniform boxes. */
static int step(State *s, const Frame *f, double *u, double *ref) {
    const double w=f->w, q=f->q[1], h=.8*.45*.175;
    const double d=.8*((.35*.35+.055*.055)/12+.175*.175);
    const double m12=d+h*cos(q);
    const double m11=1.4*((.45*.45+.065*.065)/12+.225*.225)+.8*.45*.45+d+2*h*cos(q);
    const double v=f->v[0], z=f->v[1], k=h*sin(q);
    double acc[2], peak=0;
#ifdef PHANTOM
    /* Bit 1 requests extended travel. Bit 0 caps travel and enables adaptation. */
    const double scale=f->adaptive==2 ? 4.0/3 : 1;
    const double amp[2]={.42*scale,-.36*scale}, freq[2]={w,w};
#else
    const double amp[2]={.54,-.69}, freq[2]={w,1.31*w};
#endif
    double dt=(f->now-s->tick)*1e-6;
    if (s->tick<0) dt=0;
    s->phase+=dt*s->rate;
    for (int i=0;i<2;i++) {
        double b=freq[i]*s->phase, speed=freq[i]*s->rate;
        ref[i]=amp[i]*(1-cos(b));
        double e=ref[i]-f->q[i];
        peak=fmax(peak,fabs(e));
        acc[i]=amp[i]*speed*speed*cos(b)+144*e+22*(amp[i]*speed*sin(b)-f->v[i]);
    }
    if (f->adaptive & 1) {
        /* Bounded gain scheduling. No fault label enters the controller. */
        s->gain=clip(s->gain+dt*(32*fmax(0,peak-.006)-.14*(s->gain-1)),1,1.9);
        double target=clip(1-2.5*(peak-.16),.35,1);
        s->rate+=clip(target-s->rate,-2*dt,dt);
    }
    double a=s->gain*(m11*acc[0]+m12*acc[1]-k*z*(2*v+z)+.16*v);
    double b=s->gain*(m12*acc[0]+d*acc[1]+k*v*v+.08*z);
    u[0]=clip(a,-9,9); u[1]=clip(b,-3,3);
    s->last=f->seq; s->tick=f->now;
    return (a!=u[0]) + 2*(b!=u[1]);
}

int main(void) {
    State s={-1,-1,0,1,1};
    char buf[256];
    puts("FB1 " PLATFORM);
    fflush(stdout);
    for (;;) {
        size_t n=0;
        int c, bad=0;
        while ((c=getchar())!=EOF && c!='\n') {
            if (!c || n>=sizeof(buf)-2) bad=1;
            else buf[n++]=(char)c;
        }
        if (c==EOF && !n && !bad) break;
        buf[n++]='\n'; buf[n]=0;
        double start=us(), u[2]={0}, ref[2]={0};
        Frame f={0};
        State next=s;
        const char *status=(bad || c==EOF) ? "format" : parse(buf,&f,&s);
        int sat=0;
        if (!strcmp(status,"ok")) sat=step(&next,&f,u,ref);
        double elapsed=us()-start;
        if (elapsed<0 || elapsed>4000) { status="deadline"; u[0]=u[1]=0; }
        else s=next;
        printf("%s %.0f %.0f %.0f %.12g %.12g %d %.12g %.12g %.9g %.9g %.3f\n",
            status,f.seq,f.obs,f.apply,u[0],u[1],sat,ref[0],ref[1],s.gain,s.rate,elapsed);
        fflush(stdout);
    }
    return 0;
}
