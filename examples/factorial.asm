push 5
call .fn_factorial
print
halt

.fn_factorial:
enter 1 
lstore 0

lload 0
push 1
gt 
jz .exit

lload 0
lload 0 
push 1
sub 
call .fn_factorial
mul
ret

.exit:
push 1
ret