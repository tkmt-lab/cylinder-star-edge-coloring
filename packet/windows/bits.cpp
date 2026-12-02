#include "frames.hpp"
#include <fstream>
#include <cstdint>

// Trace one ordered tuple of k distinct canonical colors around the ring.
// All roots in a block of 64 are propagated at once, without mixing their bits.
void filter(int w,int h,int period,int k,int seed,Words&words,const Group&g){
 Patch p(w,h);auto pre=p.window(0,0,w-1,h),post=p.window(1,0,w-1,h);
 unordered_map<string,int> states;
 auto id=[&](string s){int n=states.size();return states.emplace(move(s),n).first->second;};
 unordered_map<string,int> types;
 vector<Perm> representatives;
 for(int i=0;i<720;i++){
  auto key=Group::key(g.all[i]).substr(0,k);int next=types.size();
  auto[it,fresh]=types.emplace(key,next);if(fresh)representatives.push_back(g.all[i]);
 }
 int m=types.size();vector<vector<int>> action(720,vector<int>(m));
 for(int j=0;j<720;j++)for(int z=0;z<m;z++){
  string tuple;for(int i=0;i<k;i++)tuple+=char(g.all[j][representatives[z][i]]);
  action[j][z]=types.at(tuple);
 }
 struct Step{int a,b,perm,word;};
 vector<Step> arcs;vector<string> order;
 for(auto&s:words){
  int a=id(project(s,pre)),b=id(project(s,post));
  for(auto f:frames(s,pre))for(auto t:frames(s,post)){
   Perm inv,q;for(int i=0;i<6;i++)inv[f[i]]=i;
   for(int i=0;i<6;i++)q[i]=inv[t[i]];
   arcs.push_back({a,b,g.ids.at(Group::key(q)),(int)order.size()});
  }order.push_back(s);
 }
 int n=states.size();vector<bool> ok(order.size());
 vector<vector<Step>> from(n);for(auto arc:arcs)from[arc.a].push_back(arc);
 vector<uint64_t> now(n*m),next(n*m);
 for(int base=0;base<n;base+=64){
  fill(now.begin(),now.end(),0);
  for(int j=base;j<min(base+64,n);j++)now[j*m+seed]=uint64_t(1)<<(j-base);
  for(int l=1;l<period;l++){
   fill(next.begin(),next.end(),0);
   for(auto arc:arcs){
    auto out=next.data()+arc.a*m;auto in=now.data()+arc.b*m;
    auto &map=action[arc.perm];
    for(int z=0;z<m;z++)out[map[z]]|=in[z];
   }
   swap(now,next);
  }
  for(int j=base;j<min(base+64,n);j++)for(auto arc:from[j]){
   auto &map=action[arc.perm];auto in=now.data()+arc.b*m;
   for(int z=0;z<m;z++)if(map[z]==seed&&(in[z]&(uint64_t(1)<<(j-base))))ok[arc.word]=true;
  }
 }
 for(size_t i=0;i<order.size();i++)if(!ok[i])words.erase(order[i]);
 cerr<<"tuple "<<k<<"/"<<seed<<" period "<<period<<" nodes "<<n<<" words "<<order.size()<<" -> "<<words.size()<<endl;
}
int main(int argc,char**argv){
 if(argc!=7)return 2;int w=stoi(argv[1]),h=stoi(argv[2]),period=stoi(argv[3]),k=stoi(argv[4]),seed=stoi(argv[5]);
 if(k<0||k>6)return 2;
 Words words;string s;ifstream in(argv[6]);if(!in)return 3;while(in>>s)words.insert(s);
 Group g;size_t old;
 do{old=words.size();filter(w,h,period,k,seed,words,g);peel(w,h,words);}while(old!=words.size());
 vector<string> sorted(words.begin(),words.end());sort(sorted.begin(),sorted.end());for(auto&s:sorted)cout<<s<<'\n';
 return 0;
}
