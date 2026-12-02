push 2
syscall
store 0

push 2
syscall
store 4

load 0
load 4
add
push 1
syscall

load 0
load 4
mul
push 1
syscall

halt