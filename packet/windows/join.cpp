#include "patch.hpp"
#include <unordered_map>
#include <fstream>

Words join(int w,int h,bool horizontal,const Words&src){
 Patch p(w,h), small(w-horizontal,h-!horizontal);
 auto left=p.window(0,0,small.w,small.h);
 auto right=p.window(horizontal,!horizontal,small.w,small.h);
 auto start=small.window(0,0,small.w-horizontal,small.h-!horizontal);
 auto end=small.window(horizontal,!horizontal,small.w-horizontal,small.h-!horizontal);
 unordered_map<string,vector<const string*>> index;
 for(auto&s:src)index[project(s,start)].push_back(&s);
 vector<vector<int>> trans;
 if(w==h){
  // The perpendicular, transposed subwindows must also be permitted.
  for(int off=0;off<2;off++){
   vector<int> indices;
   auto tr=[&](int u){return (u%small.w+int(horizontal)*off)*w+u/small.w+int(!horizontal)*off;};
   for(auto edge:small.es){
    int a=tr(edge.u),b=tr(edge.v);
    for(int i=0;i<(int)p.es.size();i++)if(p.es[i].u==a&&p.es[i].v==b)indices.push_back(i);
   }
   if(indices.size()!=small.es.size())throw logic_error("transpose");
   trans.push_back(indices);
  }
 }
 Words out;
 for(auto&a:src){
  auto hit=index.find(project(a,end));if(hit==index.end())continue;
  string combined(p.es.size(),'?');
  for(int i=0;i<(int)left.size();i++)combined[left[i]]=a[i];
  for(auto ptr:hit->second){
   auto &b=*ptr;array<char,6> perm{};array<bool,6> taken{};
   for(int i=0;i<(int)end.size();i++){
    char c=a[end[i]];perm[b[start[i]]-'0']=c;taken[c-'0']=true;
   }
   string unused;for(int c=0;c<6;c++)if(!taken[c])unused+='0'+c;
   auto fixed=perm;
   do{
    perm=fixed;int pos=0;for(auto&r:perm)if(!r)r=unused[pos++];
    for(int i=0;i<(int)right.size();i++)combined[right[i]]=perm[b[i]-'0'];
    bool ok=true;
    for(int i=0;i<(int)p.es.size()&&ok;i++)ok=p.ok(combined,i);
    for(auto&t:trans)if(ok&&!src.count(project(combined,t)))ok=false;
    if(ok){
     char rename[6]={};char next='0';string result=combined;
     for(auto&c:result){auto&r=rename[c-'0'];if(!r)r=next++;c=r;}
     out.insert(move(result));
    }
   }while(next_permutation(unused.begin(),unused.end()));
  }
 }
 return out;
}
int main(int argc,char**argv){
 if(argc!=5)return 2;
 int w=stoi(argv[1]),h=stoi(argv[2]);string direction(argv[3]);
 Words words;string s;ifstream in(argv[4]);if(!in)return 3;
 while(in>>s)words.insert(s);
 for(char axis:direction){
  bool hor=axis=='x';
  if(hor)++w;else ++h;
  words=join(w,h,hor,words);peel(w,h,words);
 }
 vector<string> sorted(words.begin(),words.end());sort(sorted.begin(),sorted.end());
 for(auto&s:sorted)cout<<s<<'\n';
}
