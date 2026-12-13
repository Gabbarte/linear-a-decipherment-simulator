// Levenshtein normalizzata (diviso la lunghezza maggiore), tutte le coppie A x B, uscita uint8 = round(255*ned)
#include <string.h>
#include <stdint.h>
void ned_all(int nA,const int*offA,const int*lenA,const char*sA,int nB,const int*offB,const int*lenB,const char*sB,uint8_t*out){
  int prev[64],cur[64];
  for(int i=0;i<nA;i++){const char*a=sA+offA[i];int la=lenA[i];
    for(int j=0;j<nB;j++){const char*b=sB+offB[j];int lb=lenB[j];
      if(la==0||lb==0){out[(long)i*nB+j]=255;continue;}
      for(int y=0;y<=lb;y++)prev[y]=y;
      for(int x=1;x<=la;x++){cur[0]=x;for(int y=1;y<=lb;y++){int c=prev[y-1]+(a[x-1]!=b[y-1]);int d=prev[y]+1;int e=cur[y-1]+1;if(d<c)c=d;if(e<c)c=e;cur[y]=c;}memcpy(prev,cur,sizeof(int)*(lb+1));}
      int m=la>lb?la:lb;out[(long)i*nB+j]=(uint8_t)(255.0*prev[lb]/m+0.5);}}
}

// p di permutazione dei significati per m candidate: L (k), C (m x k), codici <0 = mancante.
// Per ogni candidata: concetti validi in entrambe, X osservato, nperm permutazioni (Fisher-Yates, xorshift64*), p=(1+#>=X)/(nperm+1)
static uint64_t xs(uint64_t*s){uint64_t x=*s;x^=x>>12;x^=x<<25;x^=x>>27;*s=x;return x*2685821657736338717ULL;}
void perm_all(int k,const short*L,int m,const short*C,int nperm,uint64_t seed,int*Xout,double*pout){
  short a[512],b[512];
  for(int j=0;j<m;j++){int n=0,X=0;
    for(int i=0;i<k;i++){short c=C[(long)j*k+i];if(c>=0&&L[i]>=0){a[n]=L[i];b[n]=c;X+=(L[i]==c);n++;}}
    Xout[j]=X; if(n==0){pout[j]=1.0;continue;}
    uint64_t s=seed*1000003ULL+j*7919ULL+1; long cnt=0;
    for(int t=0;t<nperm;t++){int x=0;
      for(int i=n-1;i>0;i--){int r=(int)(xs(&s)%(uint64_t)(i+1));short tmp=b[i];b[i]=b[r];b[r]=tmp;}
      for(int i=0;i<n;i++)x+=(a[i]==b[i]);
      cnt+=(x>=X);}
    pout[j]=(cnt+1.0)/(nperm+1.0);}
}
