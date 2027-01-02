/* storm STEADY SECONDS: a desktop-like number of processes, and new ones with changing names all the time */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <sys/prctl.h>
#include <sys/wait.h>
#include <unistd.h>
#include <time.h>
#include <signal.h>
static void name(const char*p,int i){char b[16];snprintf(b,16,"%s%d",p,i);prctl(PR_SET_NAME,b);}
int main(int c,char**v){int n=atoi(v[1]),s=atoi(v[2]);time_t end=time(0)+s;signal(SIGCHLD,SIG_IGN);
 for(int i=0;i<n;i++)if(!fork()){prctl(PR_SET_PDEATHSIG,SIGKILL);name("app",i);unsigned x=i;while(time(0)<end){if(i%4==0)for(volatile int k=0;k<20000;k++)x+=k;usleep(50000+i*100);}_exit(0);}
 for(int i=0;time(0)<end;i++){if(!fork()){name("job",i%6000);usleep(20000+(i%7)*20000);_exit(0);}usleep(4000);}
 return 0;}
