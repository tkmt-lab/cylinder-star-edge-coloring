#pragma once
// Rectangular patch language, modulo a single permutation of the six colors.
// Edges in row-major order: west edge then north edge at their later endpoint.
#include <algorithm>
#include <array>
#include <iostream>
#include <set>
#include <string>
#include <unordered_set>
#include <unordered_map>
#include <vector>
using namespace std;
using Words=unordered_set<string>;
struct Edge{int u,v;};
struct Patch{
 int w,h;
 vector<Edge> es;
 vector<vector<pair<int,int>>> adj;
 vector<vector<vector<int>>> ending;
 Patch(int W,int H):w(W),h(H),adj(w*h){
  auto add=[&](int u,int v){int e=es.size();es.push_back({u,v});
    adj[u].push_back({v,e});adj[v].push_back({u,e});};
  for(int v=0;v<w*h;v++){if(v%w)add(v-1,v);if(v>=w)add(v-w,v);}
  ending.resize(es.size());
  set<vector<int>> tests;
  for(int v=0;v<w*h;v++)walk({v},{},tests);
  for(auto &s:tests)ending[*max_element(s.begin(),s.end())].push_back(s);
 }
 void walk(vector<int> vs,vector<int> seq,set<vector<int>>&tests){
  for(auto [u,e]:adj[vs.back()]){
   bool close=seq.size()==3&&u==vs[0];
   if(!close&&find(vs.begin(),vs.end(),u)!=vs.end())continue;
   auto p=seq;p.push_back(e);
   if((p.size()==2||p.size()==4)&&p.front()<p.back())tests.insert(p);
   if(p.size()<4){auto t=vs;t.push_back(u);walk(t,p,tests);}
  }
 }
 bool ok(const string&s,int i)const{
  for(auto&t:ending[i]){
   if(t.size()==2){if(s[t[0]]==s[t[1]])return false;}
   else if(s[t[0]]==s[t[2]]&&s[t[1]]==s[t[3]])return false;
  }return true;
 }
 vector<int> window(int x,int y,int a,int b)const{
  vector<int> idx;
  auto inside=[&](int v){return x<=v%w&&v%w<x+a&&y<=v/w&&v/w<y+b;};
  for(int i=0;i<(int)es.size();i++)if(inside(es[i].u)&&inside(es[i].v))idx.push_back(i);
  return idx;
 }
};
string project(const string&s,const vector<int>&idx){
 char rename[6]={};char next='0';string t;t.reserve(idx.size());
 for(int i:idx){char &r=rename[s[i]-'0'];if(!r)r=next++;t+=r;}return t;
}
struct Filter{vector<int> idx;const Words *words;};
void enumerate(const Patch&p,string&s,int used,const vector<vector<Filter>>&ends,Words&out){
 int i=s.size();if(i==(int)p.es.size()){out.insert(s);return;}
 for(int c=0;c<min(6,used+1);c++){
  s+=char('0'+c);bool valid=p.ok(s,i);
  if(valid)for(auto&f:ends[i])if(!f.words->count(project(s,f.idx))){valid=false;break;}
  if(valid)enumerate(p,s,max(used,c+1),ends,out);
  s.pop_back();
 }
}
Words build(int w,int h,const Words&smaller,int a,int b){
 Patch p(w,h);vector<vector<Filter>> ends(p.es.size());
 if(a)for(int x=0;x+a<=w;x++)for(int y=0;y+b<=h;y++){
  auto idx=p.window(x,y,a,b);ends[idx.back()].push_back({idx,&smaller});
 }
 Words out;string s;enumerate(p,s,0,ends,out);return out;
}
// Arc consistency of translated windows. Every true periodic patch has
// a predecessor and a successor in each of the two directions.
void peel(int w,int h,Words&words){
 Patch p(w,h);
 array<vector<int>,4> idx={p.window(0,0,w-1,h),p.window(1,0,w-1,h),
 p.window(0,0,w,h-1),p.window(0,1,w,h-1)};
 vector<array<int,4>> ids;
 vector<vector<int>> waiting;
 vector<int> support;
 unordered_map<string,int> keys[2];
 auto id=[&](int axis,string key){
   auto[it,added]=keys[axis].emplace(move(key),support.size()/2);
   if(added){support.resize(support.size()+2);waiting.resize(waiting.size()+2);}
   return it->second;
 };
 for(auto&s:words){
  array<int,4> row;
  for(int j=0;j<4;j++){
   int slot=2*id(j/2,project(s,idx[j]))+(j%2);
   row[j]=slot;support[slot]++;
   waiting[slot^1].push_back(ids.size());
  }ids.push_back(row);
 }
 vector<bool> active(ids.size(),true);vector<int> queue;
 for(int i=0;i<(int)support.size();i++)if(!support[i])queue.push_back(i);
 size_t rounds=0,stop=queue.size();bool removed=false;
 for(size_t k=0;k<queue.size();k++){
  for(int i:waiting[queue[k]])if(active[i]){
   active[i]=false;removed=true;
   for(int slot:ids[i])if(--support[slot]==0)queue.push_back(slot);
  }
  if(k+1==stop){rounds+=removed;removed=false;stop=queue.size();}
 }
 size_t n=words.size(),i=0;
 for(auto it=words.begin();it!=words.end();){
  if(!active[i++])it=words.erase(it);else ++it;
 }
 cerr<<w<<"x"<<h<<" "<<n<<" -> "<<words.size()<<" rounds "<<rounds<<endl;
}
