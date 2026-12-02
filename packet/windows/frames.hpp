#pragma once
#include "patch.hpp"
// Frame of an overlap: canonical labels in order of first appearance,
// completed in every possible way by the as-yet unseen colors.
using Perm=array<int,6>;
vector<Perm> frames(const string&s,const vector<int>&idx){
 Perm order{};int n=0;array<bool,6> seen{};
 for(int i:idx){int c=s[i]-'0';if(!seen[c]){order[n++]=c;seen[c]=true;}}
 int used=n;for(int c=0;c<6;c++)if(!seen[c])order[n++]=c;
 vector<Perm> out;
 do{out.push_back(order);}while(next_permutation(order.begin()+used,order.end()));
 return out;
}

struct Group{
 vector<Perm> all;
 unordered_map<string,int> ids;
 static string key(Perm p){return string(p.begin(),p.end());}
 Group(){
  Perm p{0,1,2,3,4,5};
  do{ids[key(p)]=all.size();all.push_back(p);}while(next_permutation(p.begin(),p.end()));
 }
};
