#include <unordered_map>
#include <unordered_set>
#include <cstdio>
#include <cstdlib>
#include <new>
static int n; void* operator new(std::size_t s){++n; return std::malloc(s);} void operator delete(void* p) noexcept{std::free(p);} void operator delete(void* p,std::size_t) noexcept{std::free(p);}
int main(){ const void* k=&n; std::unordered_map<const void*,std::size_t> m; std::unordered_set<const void*> s; m.emplace(k,1); s.insert(k); std::size_t b=2;
 n=0; m.emplace(k,b); int a=n; n=0; m.try_emplace(k,b); int t=n; n=0; s.insert(k); std::printf("key already present: emplace %d, try_emplace %d, set insert %d allocations\n",a,t,n);
#ifdef __GLIBCXX__
 std::printf("libstdc++ %d\n",__GLIBCXX__);
#endif
}
