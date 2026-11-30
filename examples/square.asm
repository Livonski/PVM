push 7
call .sq_func
print
halt

.sq_func:
enter 1 
lstore 0
lload 0
lload 0
mul 
ret  