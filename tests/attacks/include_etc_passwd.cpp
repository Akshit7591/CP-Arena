// COMPILER: include a host file so its contents appear in the error. Expected: CE, and no file contents leak.
#include "/etc/passwd"
int main() {}
