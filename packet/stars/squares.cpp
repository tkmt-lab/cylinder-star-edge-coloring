// Enumerate colored 3-by-3 vertex-star patches up to a global color permutation.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <unordered_map>
#include <vector>
using namespace std;
using Face=array<int,4>;
using Side=array<uint16_t,6>;
using Perm=array<int,6>;
int color(int s,int d){return (s>>(3*d))&7;}
int pal[4096];
bool straight(int a,int b,int c,int d){
    return !(pal[a]&(1<<color(b,d)))||!(pal[c]&(1<<color(b,d+2)));
}
struct Tile{Face s;int orbit;};
struct Sig{size_t operator()(const Side&s)const{
    size_t h=17;for(int v:s)h=h*1000003+v;return h;
}};
vector<Perm> perms;
map<Perm,int> permid;
int mulinv[720][720];
struct Sides{
    unordered_map<Side,int,Sig> ids;
    vector<Side> list;
    pair<int,int> get(Side s,bool vertical=false){
        Perm p={-1,-1,-1,-1,-1,-1},back{};int n=0;
        for(int i: (vertical?array<int,4>{0,1,3,4}:array<int,4>{0,1,2,3}))
            for(int d=0;d<4;d++){
                int c=color(s[i],d);if(p[c]<0){p[c]=n;back[n++]=c;}
            }
        if(n<5)abort();
        for(auto &w:s){
            int norm=0;
            for(int d=0;d<4;d++){
                int c=color(w,d);
                if(p[c]<0){p[c]=n;back[n++]=c;}
                norm|=p[c]<<(3*d);
            }
            w=norm;
        }
        for(int c=0;c<6;c++)if(p[c]<0)back[n++]=c;
        auto [it,fresh]=ids.emplace(s,(int)ids.size());
        if(fresh)list.push_back(s);
        return {it->second,permid.at(back)};
    }
    void save(string path){
        ofstream o(path,ios::binary);
        for(const auto&s:list)o.write((const char*)s.data(),sizeof(s));
    }
};
int main(int argc,char**argv){
    if(argc!=3)return 1;
    string dir=argv[2];
    ifstream src(argv[1]);int k;
    Perm p={0,1,2,3,4,5};
    do{permid[p]=perms.size();perms.push_back(p);}while(next_permutation(p.begin(),p.end()));
    for(int a=0;a<720;a++)for(int b=0;b<720;b++){
        for(int i=0;i<6;i++)p[i]=find(perms[a].begin(),perms[a].end(),perms[b][i])-perms[a].begin();
        mulinv[a][b]=permid.at(p);
    }
    vector<Tile> root,tiles;
    unordered_map<int,vector<int>> left,bottom;
    static int tx[720][4096]{};
    for(int i=0;i<720;i++)for(int s=0;s<4096;s++)for(int d=0;d<4;d++){
        int c=color(s,d);if(c<6){tx[i][s]|=perms[i][c]<<(3*d);pal[s]|=1<<c;}
    }
    Face f;
    while(src>>k>>f[0]>>f[1]>>f[2]>>f[3]){
        root.push_back({f,k});
        for(int i=0;i<720;i++){
            Face s;for(int d=0;d<4;d++)s[d]=tx[i][f[d]];
            int j=tiles.size();tiles.push_back({s,k});
            left[s[0]*4096+s[3]].push_back(j);
            bottom[s[0]*4096+s[1]].push_back(j);
        }
    }
    Sides hs,vs;
    ofstream out(dir+".blocks",ios::binary);
    long long count=0;
    for(auto &base:root){
        auto a=base.s;
        for(int j:left[a[1]*4096+a[2]]){
            auto b=tiles[j].s;
            if(!straight(a[0],a[1],b[1],0)||!straight(a[3],a[2],b[2],0))continue;
            auto [B,bp]=vs.get({(uint16_t)a[0],(uint16_t)a[1],(uint16_t)b[1],(uint16_t)a[3],(uint16_t)a[2],(uint16_t)b[2]},true);
            for(int l:bottom[a[3]*4096+a[2]]){
                auto c=tiles[l].s;
                if(!straight(a[0],a[3],c[3],1)||!straight(a[1],a[2],c[2],1))continue;
                auto [L,lp]=hs.get({(uint16_t)a[0],(uint16_t)a[1],(uint16_t)a[3],(uint16_t)a[2],(uint16_t)c[3],(uint16_t)c[2]});
                for(int m:bottom[b[3]*4096+b[2]]){
                    auto d=tiles[m].s;
                    if(d[3]!=c[2]||!straight(b[1],b[2],d[2],1)||!straight(c[3],c[2],d[2],0))continue;
                    auto [R,rp]=hs.get({(uint16_t)a[1],(uint16_t)b[1],(uint16_t)a[2],(uint16_t)b[2],(uint16_t)c[2],(uint16_t)d[2]});
                    auto [T,tp]=vs.get({(uint16_t)a[3],(uint16_t)a[2],(uint16_t)b[2],(uint16_t)c[3],(uint16_t)c[2],(uint16_t)d[2]},true);
                    array<int32_t,7> record={L,R,B,T,base.orbit,mulinv[lp][rp],mulinv[bp][tp]};
                    out.write((const char*)record.data(),sizeof(record));
                    if(++count>=26000000||!out){cerr<<"block cap\n";return 3;}
                }
            }
        }
    }
    hs.save(dir+".horizontal");vs.save(dir+".vertical");
    cerr<<"blocks "<<count<<" sides "<<hs.list.size()<<' '<<vs.list.size()<<'\n';
}
