// The two old squares along each side determine a new normalized side.
// Their overlap contains a full 2-by-2 corner using at least five colors.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using Block=array<int32_t,7>;
uint64_t key(int a,int b){return (uint64_t(uint32_t(a))<<32)|uint32_t(b);}
struct Dict{
    unordered_map<uint64_t,int> ids;
    vector<array<int32_t,2>> pairs;
    int get(int a,int b){
        auto [it,fresh]=ids.emplace(key(a,b),(int)ids.size());
        if(fresh)pairs.push_back({a,b});
        return it->second;
    }
    void save(const string &name) const{
        ofstream f(name,ios::binary);
        for(const auto &p:pairs)f.write((const char*)p.data(),sizeof(p));
    }
};
int main(int argc,char**argv){
    if(argc!=4)return 1;
    ifstream in(argv[1],ios::binary);
    ofstream out(argv[2],ios::binary);
    long long cap=stoll(argv[3]);vector<Block> a;
    unordered_map<int,vector<int>> left,bottom;
    unordered_map<uint64_t,vector<int>> corner;
    Block r;
    while(in.read((char*)r.data(),sizeof(r))){
        int i=a.size();a.push_back(r);
        left[r[0]].push_back(i);bottom[r[2]].push_back(i);
        corner[key(r[0],r[2])].push_back(i);
    }
    Dict horizontal,vertical;
    long long total=0;
    for(int i=0;i<(int)a.size();i++){
        auto [l,rr,b,t,root,gx,gy]=a[i];
        for(int j:left[rr])for(int k:bottom[t]){
            auto it=corner.find(key(a[k][1],a[j][3]));
            if(it==corner.end())continue;
            for(int m:it->second){
                Block s={horizontal.get(i,k),horizontal.get(j,m),vertical.get(i,j),vertical.get(k,m),root,gx,gy};
                out.write((const char*)s.data(),sizeof(s));
                if(++total>=cap||!out){cerr<<"block cap "<<total<<'\n';return 3;}
            }
        }
    }
    horizontal.save(string(argv[2])+".hpair");vertical.save(string(argv[2])+".vpair");
    cerr<<"blocks "<<total<<" sides "<<horizontal.ids.size()<<' '<<vertical.ids.size()<<'\n';
}
