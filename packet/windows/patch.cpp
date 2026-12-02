#include "patch.hpp"
int main(int argc,char**argv){
 Words words;int a=0,b=0;
 for(int i=1;i+1<argc;i+=2){
  int w=stoi(argv[i]),h=stoi(argv[i+1]);
  words=build(w,h,words,a,b);peel(w,h,words);a=w;b=h;
 }
 vector<string> sorted(words.begin(),words.end());sort(sorted.begin(),sorted.end());
 for(auto&s:sorted)cout<<s<<'\n';
 return 0;
}
