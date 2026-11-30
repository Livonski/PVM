push 1
push 0
istore

push 2
push 4
istore

push 3
push 8
istore

push 4
push 12
istore

push 5
push 16
istore

push 0
push 20
istore

push 0
push 24
istore

.loop:
    push 20
    iload
    push 20
    lt
    jz .end

    push 24
    iload
    push 20
    iload
    iload
    add
    push 24
    istore

    push 20
    iload
    push 4
    add
    push 20
    istore

    jmp .loop

.end:
    push 24
    iload
    print
    halt
