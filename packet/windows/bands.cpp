#include <fstream>
#include "patch.hpp"
// Full horizontal rings. Fix the first window's color names and glue one
// new column at a time. At the right seam compare all overlapping edges.

int main(int argc,char**argv){
 if(argc!=5&&argc!=6)return 2;
 int w=stoi(argv[1]),h=stoi(argv[2]),period=stoi(argv[3]);if(period<w)return 2;
 Patch p(w,h);auto left=p.window(0,0,w-1,h),right=p.window(1,0,w-1,h);
 int stride=2*h-1;
 vector<int> coords;
 for(auto e:p.es){int x=e.u%w,y=e.u/w;
  coords.push_back(x*stride+(e.v%w==x?y:h-1+y));}
 unordered_map<string,vector<string>> byleft;vector<string> all;
 ifstream in(argv[4]);if(!in)return 3;string s;
 while(in>>s){byleft[project(s,left)].push_back(s);all.push_back(s);}
 Words rings;
 vector<int> identity(period*stride);for(int i=0;i<period*stride;i++)identity[i]=i;
 string band(period*stride,'?');
 auto put=[&](int x,const string&pat,const array<char,6>&perm,vector<int>&changed){
  for(int i=0;i<(int)coords.size();i++){
   int pos=(x*stride+coords[i])%band.size();char c=perm[pat[i]-'0'];
   if(band[pos]=='?'){changed.push_back(pos);band[pos]=c;}
   else if(band[pos]!=c)return false;
  }return true;
 };
 auto next=[&](auto&&self,int x,const string&last)->void{
  if(x==period){
   if(band.find('?')!=string::npos)throw logic_error("unassigned edge");
   rings.insert(project(band,identity));return;
  }
  auto it=byleft.find(project(last,right));if(it==byleft.end())return;
  for(auto&pat:it->second){
   array<char,6> fixed{};array<bool,6> used{};
   for(int j:left){int pos=(x*stride+coords[j])%band.size();
    char c=band[pos];if(c=='?')throw logic_error("unknown overlap");
    fixed[pat[j]-'0']=c;used[c-'0']=true;
   }
   string free;for(int c=0;c<6;c++)if(!used[c])free+='0'+c;
   do{
    auto perm=fixed;int off=0;for(auto&v:perm)if(!v)v=free[off++];
    vector<int> changed;
    if(put(x,pat,perm,changed))self(self,x+1,pat);
    for(int i:changed)band[i]='?';
   }while(next_permutation(free.begin(),free.end()));
  }
 };
 for(auto&initial:all){
  array<char,6> id{'0','1','2','3','4','5'};vector<int> changed;
  if(!put(0,initial,id,changed))throw logic_error("initial");
  next(next,1,initial);for(int i:changed)band[i]='?';
 }
 size_t count=rings.size();cerr<<"full rings "<<period<<"x"<<h<<" "<<count<<endl;
 if(argc==6){
  vector<string> initial(rings.begin(),rings.end());sort(initial.begin(),initial.end());
  ofstream out(argv[5]);out.exceptions(ios::failbit|ios::badbit);
  for(auto&t:initial)out<<t<<'\n';
 }
 vector<int> top,bottom;
 for(int x=0;x<period;x++){
  for(int i=0;i<h-2;i++){top.push_back(x*stride+i);bottom.push_back(x*stride+i+1);}
  for(int i=0;i<h-1;i++){top.push_back(x*stride+h-1+i);bottom.push_back(x*stride+h+i);}
 }
 while(!rings.empty()){
  Words a,b;
  for(auto&t:rings){a.insert(project(t,top));b.insert(project(t,bottom));}
  size_t n=rings.size();
  for(auto it=rings.begin();it!=rings.end();){
   if(!a.count(project(*it,bottom))||!b.count(project(*it,top)))it=rings.erase(it);else ++it;
  }
  cerr<<"vertical "<<n<<" -> "<<rings.size()<<endl;
  if(n==rings.size())break;
 }
 vector<string> sorted(rings.begin(),rings.end());sort(sorted.begin(),sorted.end());
 for(auto&t:sorted)cout<<t<<'\n';
}
