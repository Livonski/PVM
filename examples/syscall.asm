push 3
syscall
store 4

push 2
syscall
store 0

load 0
load 0
mul

push 1
syscall

push 123
store 16

push 16
push 4
push 4
syscall

push 3
syscall

load 4
sub

push 1
syscall

halt