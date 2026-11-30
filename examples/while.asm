push 0
store 0
push 1
store 4

.wCondition:
load 4
push 5
gt
jz .wBody
jmp .pEnd

.wBody:
load 0 
load 4
add
store 0

load 4
push 1
add
store 4

jmp .wCondition

.pEnd:
load 0
print 
halt