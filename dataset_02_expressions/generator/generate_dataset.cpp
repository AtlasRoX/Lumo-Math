#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <climits>
#include <iomanip>
#include <iostream>
#include <map>
#include <functional>
#include <chrono>
#include <numeric>
#include <random>
#include <sstream>
#include <string>
#include <unordered_set>
#include <vector>

using i128 = __int128_t;
using u128 = __uint128_t;

static const long long LIM = 1000000000000LL;
static const int MAX_DIGITS = 12;
static const int MAX_EXPR = 180;
static const int MAIN_DEPTH = 6;
static const uint64_t DEFAULT_SEED = 20260922ULL;
static const std::vector<std::string> FIELDS={"id","expression","result","exact_result","difficulty","operation_count","ast_depth","max_operand_digits","has_parentheses","parenthesis_depth","has_decimal","has_division","has_modulo","has_negative","has_power","has_sqrt","has_abs","precedence_sensitive","primary_operation","generation_seed","ast_hash"};
static const std::map<std::string,int> ROOT_TRAIN={{"+",180000},{"-",180000},{"*",180000},{"/",120000},{"%",25000},{"^",25000},{"sqrt",20000},{"abs",20000}};


struct Rat {
    long long n=0,d=1;
};
static long long absll(long long x){return x<0?-x:x;}
static i128 abs128(i128 x){return x<0?-x:x;}
static i128 gcd128(i128 a,i128 b){a=abs128(a);b=abs128(b);while(b){i128 t=a%b;a=b;b=t;}return a?a:1;}
static Rat norm(i128 n,i128 d){
    if(d==0) throw std::runtime_error("zero denominator");
    if(d<0){n=-n;d=-d;}
    if(n==0) return {0,1};
    i128 g=gcd128(n,d); n/=g; d/=g;
    if(n > (i128)LLONG_MAX || n < (i128)LLONG_MIN || d > (i128)LLONG_MAX) throw std::runtime_error("rational overflow");
    return {(long long)n,(long long)d};
}
static Rat add(Rat a,Rat b){return norm((i128)a.n*b.d+(i128)b.n*a.d,(i128)a.d*b.d);} 
static Rat subr(Rat a,Rat b){return norm((i128)a.n*b.d-(i128)b.n*a.d,(i128)a.d*b.d);} 
static Rat mul(Rat a,Rat b){return norm((i128)a.n*b.n,(i128)a.d*b.d);} 
static Rat divr(Rat a,Rat b){if(b.n==0)throw std::runtime_error("div0");return norm((i128)a.n*b.d,(i128)a.d*b.n);} 
static Rat absr(Rat a){return a.n<0?Rat{-a.n,a.d}:a;}
static Rat powr(Rat a,int e){
    if(e==0){if(a.n==0)throw std::runtime_error("0^0");return {1,1};}
    Rat r{1,1};for(int i=0;i<e;i++)r=mul(r,a);return r;
}
static long long modr(Rat a,Rat b){
    if(a.d!=1||b.d!=1||b.n<=0)throw std::runtime_error("mod");
    return a.n%b.n;
}
static bool safe(Rat a){return std::llabs(a.n)<=LIM && a.d<=LIM && a.d>0 && std::max((int)std::to_string(std::llabs(a.n)).size(),(int)std::to_string(a.d).size())<=MAX_DIGITS;}

struct Node {
    std::string op; // const,+,-,*,/,%,^,sqrt,abs,neg
    Node *l=nullptr,*r=nullptr;
    Rat v{0,1};
    std::string lit;
};

static long long psq(long long n);
static Rat ev(const Node* n);

static int prec(const std::string& op){
    if(op=="+")return 10;if(op=="-")return 10;if(op=="*")return 20;if(op=="/")return 20;if(op=="%")return 20;
    if(op=="neg")return 30;if(op=="^")return 40;if(op=="sqrt"||op=="abs")return 50;return 60;
}

static std::string fmt_rat(Rat a){
    if(a.d==1) return std::to_string(a.n);
    long long d=a.d,t=d;int p2=0,p5=0;while(t%2==0){t/=2;p2++;}while(t%5==0){t/=5;p5++;}
    if(t==1 && std::max(p2,p5)<=8){
        int scale=std::max(p2,p5);i128 scaled=(i128)a.n;for(int i=0;i<scale;i++)scaled*=10; scaled/=a.d;
        bool neg=scaled<0;if(neg)scaled=-scaled;std::string s;
        unsigned long long u=(unsigned long long)scaled;s=std::to_string(u); if((int)s.size()<=scale)s=std::string(scale+1-s.size(),'0')+s;
        if(scale){s.insert(s.end()-scale,'.');while(!s.empty()&&s.back()=='0')s.pop_back();if(!s.empty()&&s.back()=='.')s.pop_back();}
        return std::string(neg?"-":"")+s;
    }
    return std::to_string(a.n)+"/"+std::to_string(a.d);
}

static std::string ser(const Node* n){
    if(n->op=="const")return n->lit;
    if(n->op=="neg") return "-("+ser(n->l)+")";
    if(n->op=="sqrt"||n->op=="abs")return n->op+"("+ser(n->l)+")";
    int p=prec(n->op);std::string l=ser(n->l),r=ser(n->r);
    if(n->l->op!="const"&&prec(n->l->op)<=p)l="("+l+")";
    if(n->op=="^" && n->l->op=="const" && !n->l->lit.empty() && n->l->lit[0]=='-') l="("+l+")";
    if(n->r->op!="const"&&prec(n->r->op)<=p)r="("+r+")";
    return l+" "+n->op+" "+r;
}
static int count_ops(const Node* n){return n->op=="const"?0:1+count_ops(n->l)+(n->r?count_ops(n->r):0);} 
static int dep(const Node* n){return n->op=="const"?0:1+std::max(dep(n->l),n->r?dep(n->r):0);} 
static std::string ast_fingerprint(const Node* n){
    std::string s;
    std::function<void(const Node*)> f=[&](const Node* x){
        s+=x->op+":"; if(x->op=="const") s+=x->lit; s+="["; if(x->l)f(x->l); s+=","; if(x->r)f(x->r); s+="]";
    };
    f(n);
    uint64_t h=1469598103934665603ULL;
    for(unsigned char c: s){ h ^= c; h *= 1099511628211ULL; }
    std::ostringstream o; o<<std::hex<<std::setfill('0')<<std::setw(16)<<h;
    return o.str();
}
struct Feat{int ops,depth,maxdigits,paren,pdepth,decimal,divi,mod,neg,power,sqrt,abs,prec_sens;};
static Feat feats(const Node* n){
    std::string e=ser(n);Feat f{count_ops(n),dep(n),1,(int)(e.find('(')!=std::string::npos),0,0,0,0,0,0,0,0,0};
    int cur=0;for(char c:e){if(c=='('){cur++;f.pdepth=std::max(f.pdepth,cur);}else if(c==')')cur--;}
    std::function<void(const Node*)> w=[&](const Node* x){if(x->op=="const"){int digits=0;for(char c:x->lit)if(std::isdigit((unsigned char)c))digits++;f.maxdigits=std::max(f.maxdigits,digits);if(x->lit.find('.')!=std::string::npos)f.decimal=1;return;}if(x->op=="/")f.divi=1;if(x->op=="%")f.mod=1;if(x->op=="neg")f.neg=1;if(x->op=="^")f.power=1;if(x->op=="sqrt")f.sqrt=1;if(x->op=="abs")f.abs=1;if(x->l)w(x->l);if(x->r)w(x->r);};w(n);
    f.prec_sens=(e.find('(')!=std::string::npos && (e.find(" * ")!=std::string::npos||e.find(" / ")!=std::string::npos||e.find(" % ")!=std::string::npos) && (e.find(" + ")!=std::string::npos||e.find(" - ")!=std::string::npos));
    return f;
}

static std::mt19937_64 rng; 
static int randint(int a,int b){std::uniform_int_distribution<int>d(a,b);return d(rng);} 
static bool coin(double p){std::bernoulli_distribution d(p);return d(rng);} 
static Node* make_const(long long v){Node*n=new Node;n->op="const";n->v={v,1};n->lit=std::to_string(v);return n;}
static Node* make_decimal(){int places=randint(1,3);int md=2;long long whole=randint(0,99),tail=randint(1,(int)std::pow(10,places)-1);long long den=1;for(int i=0;i<places;i++)den*=10;Rat v=norm((i128)whole*den+tail,den);if(coin(.25))v.n=-v.n;Node*n=new Node;n->op="const";n->v=v;n->lit=fmt_rat(v);return n;}
static Node* leaf(int md,double decp,bool positive=false,bool wide=false){
    if(decp>0 && coin(decp) && !positive && !wide)return make_decimal();
    int digits=md+(wide?1:0);long long hi=1;for(int i=0;i<digits;i++)hi*=10;hi-=1;long long lo=positive?1:0;long long v=randint((int)lo,(int)std::min<long long>(hi,99999999));if(!positive&&coin(.12))v=-v;return make_const(v);
}
static std::pair<int,int> split_bal(int total){if(total<=0)return {0,0};int mid=total/2;int span=std::min(2,total/3);int a=mid+(span?randint(-span,span):0);a=std::max(0,std::min(total,a));return {a,total-a};}

static Node* int_tree(int nops,int md,bool positive){
    if(nops==0)return leaf(md,0,positive,false);
    std::string op=positive?(coin(.5)?"+":"*"):(std::vector<std::string>{"+","-","*"})[randint(0,2)];auto [a,b]=split_bal(nops-1);Node*n=new Node;n->op=op;n->l=int_tree(a,md,positive);n->r=int_tree(b,md,positive);return n;
}
static Node* general(int nops,int md,const std::string& forced="",double decp=.08){
    if(nops==0)return leaf(md,decp,false,false);
    std::string op=forced;
    if(op.empty()){
        std::vector<std::string> ops={"+","-","*","/","%","^","abs","sqrt","neg"};
        std::vector<double> w={30,30,24,9,2,2,1.5,1,.5};std::discrete_distribution<int>d(w.begin(),w.end());op=ops[d(rng)];
    }
    if(op=="sqrt"){
        if(nops==1){long long k=randint(0,9999);Node*n=new Node;n->op="sqrt";n->l=make_const(k*k);return n;}
        if(nops<2)throw std::runtime_error("sqrt count");
        Node*core=nullptr;
        if(nops==2){long long k=randint(0,999999);core=make_const(k);}
        else {core=int_tree(nops-2,(nops==3)?2:1,false);}
        Node*p=new Node;p->op="^";p->l=core;p->r=make_const(2);Node*n=new Node;n->op="sqrt";n->l=p;return n;
    }
    if(op=="abs"){
        if(nops==1){long long x=randint(1,99999);if(coin(.5))x=-x;Node*n=new Node;n->op="abs";n->l=make_const(x);return n;}
        Node*n=new Node;n->op="abs";n->l=general(nops-1,md,"",decp);return n;
    }
    if(op=="neg"){Node*n=new Node;n->op="neg";n->l=general(nops-1,md,"",decp);return n;}
    if(op=="^"){
        Node*n=new Node;n->op="^";
        if(nops==1){
            long long base=randint(0,1999); int e=randint(0,3); if(base==0&&e==0)e=1;
            n->l=make_const(base); n->r=make_const(e); return n;
        }
        n->l=(nops==2?int_tree(nops-1,2,false):int_tree(nops-1,1,false)); int e=randint(0,3); try{if(ev(n->l).n==0&&e==0)e=1;}catch(...){e=1;} n->r=make_const(e); return n;
    }
    auto [a,b]=split_bal(nops-1);Node*n=new Node;n->op=op;
    if(op=="%"){
        n->l=int_tree(a,std::min(md,2),false);n->r=int_tree(b,std::min(md,2),true);
    } else {
        n->l=general(a,md,"",decp);n->r=(op=="/")?int_tree(b,std::min(md,2),true):general(b,md,"",decp);
    }
    return n;
}

static Rat ev(const Node* n){
    if(n->op=="const")return n->v;if(n->op=="neg")return norm(-(i128)ev(n->l).n,ev(n->l).d);if(n->op=="abs")return absr(ev(n->l));if(n->op=="sqrt"){Rat x=ev(n->l);long long rn=psq(x.n),rd=psq(x.d);if(rn<0||rd<0)throw std::runtime_error("sqrt");return norm(rn,rd);}Rat a=ev(n->l),b=ev(n->r);
    if(n->op=="+")return add(a,b);if(n->op=="-")return subr(a,b);if(n->op=="*")return mul(a,b);if(n->op=="/")return divr(a,b);if(n->op=="%")return {modr(a,b),1};if(n->op=="^"){if(b.d!=1||b.n<0||b.n>6)throw std::runtime_error("pow");return powr(a,(int)b.n);}throw std::runtime_error("op");
}
static long long psq(long long n){if(n<0)return -1;long long r=(long long)std::sqrt((long double)n);while((i128)r*r>n)r--;while((i128)(r+1)*(r+1)<=n)r++;return (i128)r*r==n?r:-1;}

static std::vector<std::string> rootlist(size_t n){std::vector<std::string>a;for(auto [op,q0]:ROOT_TRAIN){size_t q=(size_t)std::llround((double)n*q0/750000.0);for(size_t i=0;i<q;i++)a.push_back(op);}while(a.size()<n)a.push_back("+");while(a.size()>n)a.pop_back();std::shuffle(a.begin(),a.end(),rng);return a;}

static std::vector<std::string> level_list(size_t n){std::vector<std::string>a;size_t c1=std::llround(n*.10),c2=std::llround(n*.24),c3=std::llround(n*.30),c4=std::llround(n*.24);size_t c5=n-c1-c2-c3-c4;for(size_t i=0;i<c1;i++)a.push_back("L1");for(size_t i=0;i<c2;i++)a.push_back("L2");for(size_t i=0;i<c3;i++)a.push_back("L3");for(size_t i=0;i<c4;i++)a.push_back("L4");for(size_t i=0;i<c5;i++)a.push_back("L5");std::shuffle(a.begin(),a.end(),rng);return a;}

static void write_header(std::ofstream&w){for(size_t i=0;i<FIELDS.size();i++){if(i)w<<',';w<<FIELDS[i];}w<<'\n';}
static std::string csvq(const std::string&s){std::string o="\"";for(char c:s){if(c=='\"')o+="\"\"";else o+=c;}return o+"\"";}
static void write_row(std::ofstream&w,const Node*n,const std::string&id,long long seed){Rat v=ev(n);Feat f=feats(n);std::string e=ser(n);int ops=f.ops;std::string diff=ops==1?"L1":ops<=3?"L2":ops<=4?"L3":ops<=7?"L4":"L5";std::vector<std::string> vals={id,csvq(e),csvq(fmt_rat(v)),csvq(std::to_string(v.n)+"/"+std::to_string(v.d)),diff,std::to_string(ops),std::to_string(f.depth),std::to_string(f.maxdigits),std::to_string(f.paren),std::to_string(f.pdepth),std::to_string(f.decimal),std::to_string(f.divi),std::to_string(f.mod),std::to_string(f.neg),std::to_string(f.power),std::to_string(f.sqrt),std::to_string(f.abs),std::to_string(f.prec_sens),n->op,std::to_string(seed),ast_fingerprint(n)};for(size_t i=0;i<vals.size();i++){if(i)w<<',';w<<vals[i];}w<<'\n';}

// Deep-copy-free ownership is intentionally process-local; memory is bounded by the live tree per row.
static void free_tree(Node*n){if(!n)return;free_tree(n->l);free_tree(n->r);delete n;}

int main(int argc,char**argv){
    std::string out="/mnt/data/dataset_02_expressions";
    if(argc>1) out=argv[1];
    uint64_t seed=DEFAULT_SEED; if(argc>2) seed=std::strtoull(argv[2],nullptr,10);
    std::system(("mkdir -p "+out+"/data "+out+"/diagnostics").c_str());
    std::unordered_set<std::string> used; used.reserve(1050000);
    struct Spec{const char*fn;size_t n;uint64_t off;const char*mode;};
    std::vector<Spec> specs={{"train.csv",750000,0,"train"},{"validation.csv",75000,1,"validation"},{"test.csv",75000,2,"test"},{"extrapolation_length.csv",50000,3,"length"},{"extrapolation_depth.csv",50000,4,"depth"}};
    auto start=std::chrono::steady_clock::now();
    for(const auto &sp:specs){
        rng.seed(seed+sp.off);
        auto roots=rootlist(sp.n);
        auto lv=(std::string(sp.mode)=="train"||std::string(sp.mode)=="validation"||std::string(sp.mode)=="test")?level_list(sp.n):std::vector<std::string>();
        std::ofstream w(out+"/data/"+sp.fn); write_header(w);
        for(size_t i=0;i<sp.n;i++){
            bool ok=false;
            for(int attempt=0;attempt<80 && !ok;attempt++){
                Node* tree=nullptr;
                try{
                    const std::string root=roots[i]; int ops=1,md=3;
                    if(std::string(sp.mode)=="train"||std::string(sp.mode)=="validation"||std::string(sp.mode)=="test"){
                        std::string L=lv[i];
                        ops=L=="L1"?1:L=="L2"?randint(2,3):L=="L3"?randint(3,4):L=="L4"?randint(5,7):8;
                        md=(L=="L1")?3:((L=="L2"||L=="L3")?2:3);
                        tree=general(ops,md,root,.10);
                        if(dep(tree)>MAIN_DEPTH){free_tree(tree);tree=nullptr;continue;}
                    } else if(std::string(sp.mode)=="length"){
                        ops=randint(9,16);md=3;tree=general(ops,md,root,.05);
                        if(dep(tree)>6){free_tree(tree);tree=nullptr;continue;}
                    } else {
                        ops=randint(8,12); int td=randint(7,9); md=3;
                        std::function<Node*(int,int,const std::string&)> deep=[&](int no,int de,const std::string& forced)->Node*{
                            if(de==0) return leaf(md,.04);
                            if(no<de) throw std::runtime_error("depth budget");
                            std::string o=forced;
                            if(o=="sqrt") throw std::runtime_error("sqrt special");
                            if(o=="abs"){Node*n=new Node;n->op="abs";n->l=deep(no-1,de-1,"");return n;}
                            if(o=="neg"){Node*n=new Node;n->op="neg";n->l=deep(no-1,de-1,"");return n;}
                            if(o.empty()) o=(std::vector<std::string>{"+","-","*"})[randint(0,2)];
                            int extra=no-de; int spine=no-1-extra;
                            if(spine<de-1) throw std::runtime_error("spine");
                            Node*n=new Node;n->op=o;n->l=deep(spine,de-1,"");
                            if(o=="%") n->r=int_tree(extra,2,true);
                            else if(o=="/") n->r=int_tree(extra,2,true);
                            else n->r=extra?general(extra,md,"",.04):leaf(md,.04);
                            return n;
                        };
                        if(root=="sqrt"){
                            if(ops<2||td<2||ops<td) continue;
                            int coreOps=ops-2,coreDepth=td-2; if(coreOps<coreDepth) continue;
                            Node*core=deep(coreOps,coreDepth,"");Node*p=new Node;p->op="^";p->l=core;p->r=make_const(2);tree=new Node;tree->op="sqrt";tree->l=p;
                        } else if(root=="^"){
                            if(ops<1||td<1||ops<td) continue;
                            Node*base=deep(ops-1,td-1,"");int e=randint(0,6);if(ev(base).n==0&&e==0)e=1;tree=new Node;tree->op="^";tree->l=base;tree->r=make_const(e);
                        } else {
                            tree=deep(ops,td,root);
                        }
                        if(dep(tree)<7||dep(tree)>9){free_tree(tree);tree=nullptr;continue;}
                    }
                    Rat v=ev(tree);Feat f=feats(tree);std::string e=ser(tree);
                    if(!safe(v)||e.size()>MAX_EXPR){free_tree(tree);tree=nullptr;continue;}
                    if(used.insert(e).second){write_row(w,tree,std::string(sp.mode)+"_"+std::to_string(i+1),seed+sp.off+i);ok=true;}
                    free_tree(tree);tree=nullptr;
                }catch(...){if(tree)free_tree(tree);}
            }
            if(!ok){std::string dbgL=(std::string(sp.mode)=="train"||std::string(sp.mode)=="validation"||std::string(sp.mode)=="test")?lv[i]:"-";std::cerr<<"FAILED "<<sp.fn<<" row "<<i<<" root="<<roots[i]<<" level="<<dbgL<<"\n";return 2;}
            if((i+1)%100000==0)std::cerr<<sp.fn<<" "<<i+1<<"\n";
        }
    }
    auto sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
    std::cerr<<"MAIN DONE unique expressions="<<used.size()<<" seconds="<<sec<<"\n";
    return 0;
}
