push 5
push 4
mul
alloc
push 0
istore

push 10
push 0
iload
istore

push 20
push 0
iload
push 4
add
istore

push 30
push 0
iload
push 8
add
istore


push 40
push 0
iload
push 12
add
istore

push 50
push 0
iload
push 16
add
istore

push 0
push 4
istore

push 0
push 8
istore

.loop:
    push 8
    iload
    push 5
    lt
    jz .end

    push 4
    iload

    push 0
    iload
    push 8
    iload
    push 4
    mul
    add
    iload

    add
    push 4
    istore

    push 8
    iload
    push 1
    add
    push 8
    istore

    jmp .loop

.end:
    push 4
    iload
    print

    push 0
    iload
    free

    halt