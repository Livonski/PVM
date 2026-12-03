from dataclasses import dataclass, field
from enum import Enum

import array
import sys
import time

ADRESS = 0
LABEL  = 1

HEAPSTART = 64

#instruction reference
#OP(dec/hex), Assembly name, parameters (name-s/u size) (0 - no parameters)
#1  /01 - PUSH    value-s4
#10 /0A - ADD     0
#12 /0C - MUL     0
#13 /0D - SUB     0
#14 /0E - DIV     0
#15 /0F - MOD     0
#16 /10 - AND     0
#17 /11 - OR      0
#18 /12 - XOR     0
#19 /13 - SHL     0
#20 /14 - SHR     0
#32 /20 - STORE   adress-u1
#33 /21 - LOAD    adress-u1
#34 /22 - LSTORE  index-u1
#35 /23 - LLOAD   index-u1
#36 /24 - ISTORE  0
#37 /25 - ILOAD   0
#38 /26 - STORE8  adress-u1
#39 /27 - LOAD8   adress-u1
#46 /2E - ALLOC   0
#47 /2F - FREE    0
#48 /30 - EQ      0
#49 /31 - LT      0
#50 /32 - GT      0
#64 /40 - JMP     instruction-u1
#65 /41 - JZ      instruction-u1
#66 /42 - CALL    adress u1
#67 /43 - RET     0
#68 /44 - ENTER   count-u1
#80 /50 - SYSCALL 0
#254/FE - PRINT   0
#255/FF - HALT    0


class OP(Enum):
    PUSH    = 1
    ADD     = 10
    MUL     = 12
    SUB     = 13
    DIV     = 14
    MOD     = 15
    AND     = 16
    OR      = 17
    XOR     = 18
    SHL     = 19
    SHR     = 20
    STORE   = 32
    LOAD    = 33
    LSTORE  = 34
    LLOAD   = 35
    ISTORE  = 36
    ILOAD   = 37
    STORE8  = 38
    LOAD8   = 39
    ALLOC   = 46
    FREE    = 47
    EQ      = 48
    LT      = 49
    GT      = 50
    JMP     = 64
    JZ      = 65
    CALL    = 66
    RET     = 67
    ENTER   = 68
    SYSCALL = 80
    PRINT   = 254
    HALT    = 255

class syscallTable(Enum):
    WRITE_INT   = 1
    READ_INT    = 2
    TIME_MS     = 3
    DUMP_MEMORY = 4
    WRITE_CHAR  = 16


class memorySize(Enum):
    STACK        = 256
    REGISTERS    = 256
    CALLSTACK    = 32
    LMINDEX      = 32
    LMCOUNT      = 32
    LMDATA       = 256
    INSTRUCTIONS = 256




@dataclass
class vData:
    size:   int
    signed: bool

S32BI = vData(4, True)
U8BI  = vData(1, False)
VOID  = vData(0, False)

@dataclass
class memoryBlock:
    st:     int
    size:   int
    isFree: bool

@dataclass
class stack:
    na: int
    sp: int
    capacity: int
    items: bytearray

@dataclass
class registers:
    numRegisters: int
    items: bytearray

@dataclass
class PVM:
    data:         stack
    RAM:          registers
    callstack:    stack
    LMIndex:      stack
    LMCount:      stack
    LMData:       registers
    instructions: stack
    blockTable:   array.array = field(default_factory=lambda: array.array('B'))

def stackPush(s, v):
    if(s.na + 4 > s.capacity):
        raise MemoryError("Stack overflow")
    s.items[s.na:s.na + 4] = v.to_bytes(4, byteorder = "little", signed = True)
    s.sp = s.sp + 4
    s.na = s.na + 4

def stackPop(s):
    if(s.sp == -1):
        raise MemoryError("Stack underflow")
    v = stackRead(s)
    s.na = s.na - 4
    s.sp = s.sp - 4
    return int.from_bytes(v, byteorder = "little", signed = True)

def stackRead(s):
    #for a case where we attempt to read a 0 element of the stack
    if(s.sp == -1):
        raise MemoryError("Stack is empty")
    return s.items[s.sp - 3:s.sp + 1]

def registerStore(r, v, adrr, vType):
    if(adrr + vType.size > HEAPSTART or adrr < 0):
        raise MemoryError(f"Trying to write to a register({adrr}:{adrr+vType.size}) outside of memory({HEAPSTART})")
    r.items[adrr:adrr + vType.size] = v.to_bytes(vType.size, byteorder = "little", signed = vType.signed)

def registerLoad(r, adrr, vType):
    if(adrr + vType.size > HEAPSTART or adrr < 0):
        raise MemoryError(f"Trying to read a register({adrr}:{adrr+vType.size}) outside of memory({HEAPSTART})")
    v = r.items[adrr:adrr + vType.size]
    return int.from_bytes(v, byteorder = "little", signed = vType.signed)

def localMemoryAllocate(VM, count, size):
    totalLocalMemoryUsed = 0
    OLMCNA = VM.LMCount.na
    VM.LMCount.na = 0
    for i in range(0, OLMCNA):
        v = stackRead(VM.LMCount)
        totalLocalMemoryUsed += int.from_bytes(v, byteorder = "little", signed = False)
        VM.LMCount.na += 1
    stackPush(VM.LMIndex, totalLocalMemoryUsed)
    stackPush(VM.LMCount, count*size)

def localMemoryStore(VM, v, ladrr, size):
    lCount = int.from_bytes(stackRead(VM.LMCount), byteorder = "little", signed = False)
    if(ladrr + size > lCount):
        raise MemoryError(f"Trying to read a local adress({ladrr}) outside of allocated adress space({lCount})")
    adrr = int.from_bytes(stackRead(VM.LMIndex), byteorder = "little", signed = False) + ladrr
    registerStore(VM.LMData, v, adrr, size)

def localMemoryLoad(VM, ladrr, size):
    lCount = int.from_bytes(stackRead(VM.LMCount), byteorder = "little", signed = False)
    if(ladrr + size > lCount):
        raise MemoryError(f"Trying to write to a local adress({ladrr}) outside of allocated adress space({lCount})")
    adrr = int.from_bytes(stackRead(VM.LMIndex), byteorder = "little", signed = False) + ladrr
    return registerLoad(VM.LMData, adrr, size)

def heapAlloc(dBlocks, bSize):
    if bSize % 4 != 0:
        raise IndexError(f"Wrong heap block size({bSize}), heap allows only blocks divisible by 4")
    for block in dBlocks:
        if block.size >= bSize and block.isFree:
            nBlock = memoryBlock(block.st, bSize, False)
            block.st   += bSize
            block.size -= bSize
            if block.size == 0:
                dBlocks.remove(block)
            dBlocks.append(nBlock)
            return nBlock.st
    raise MemoryError(f"Failed to allocate {bSize} bytes on a heap")
    return -1

def heapFree(dBlocks, adrr):
    rBlock = 0
    for block in dBlocks:
        if block.st == adrr:
            rBlock = block
            break

    if rBlock == 0:
        raise ReferenceError(f"Invalid heap free pointer - {adrr}")

    if rBlock.isFree:
        raise MemoryError(f"Double free - {rBlock}")

    rBlock.isFree = True

    prev = 0
    for block in dBlocks:
        if not block.isFree:
            prev = block
            continue
        if prev != 0 and prev.isFree:
            block.st = prev.st
            block.size += prev.size
            dBlocks.remove(prev)
        
        prev = block

    
def readNextInstruction(s, bLen):
    if(s.sp + bLen.size > s.na):
        raise MemoryError("Trying to read instructions outside of memory")
    operand = s.items[s.sp:s.sp + bLen.size]
    s.sp = s.sp + bLen.size
    return int.from_bytes(operand, byteorder = "little", signed = bLen.signed)

def loadInstruction(s, operand, args, argSize):
    #OP size is always 1 byte, args are represented as 32b integers so 4 bytes for each arg
    opSize = 1 + len(args) * argSize
    if(s.na + opSize > s.capacity):
        raise MemoryError("Instruction stack overflow")
    s.items[s.na] = operand
    s.na += 1
    for arg in args:
        s.items[s.na:s.na + argSize] = arg.to_bytes(argSize, byteorder="little", signed =(argSize == 4))
        s.na += argSize

def printVM(vm):
    print("Stack:")
    print(VM.data.items)

    print("Registers:")
    print(VM.RAM.items)

    print("Instructions:")
    print(VM.instructions.items)

def to_i32(value: int) -> int:
    value &= 0xFFFFFFFF

    if value >= 0x80000000:
        value -= 0x100000000

    return value

def vFit(v, t: vData):
    v = v.to_bytes(v.bit_length(), byteorder = "little", signed = t.signed)
    return int.from_bytes(v[0:t.size], byteorder = "little", signed = t.signed)

def cDiv(a, b):
    res = float(a) / float(b)
    return int(abs(res))

def cMod(a, b):
    div = cDiv(a, b)
    sign = (a > 0) - (a < 0)
    return (abs(a) - div * b) * sign

tStart = time.monotonic()

startBlock = memoryBlock(HEAPSTART, memorySize.REGISTERS.value - HEAPSTART, True)

data         = stack(sp = -1, na = 0, capacity = memorySize.STACK.value, items = bytearray(memorySize.STACK.value))
RAM          = registers(numRegisters = memorySize.REGISTERS.value, items = bytearray(memorySize.REGISTERS.value))
instructions = stack(sp = 0, na = 0,  capacity = memorySize.INSTRUCTIONS.value, items = bytearray(memorySize.INSTRUCTIONS.value))
callstack    = stack(sp = -1, na = 0, capacity = memorySize.CALLSTACK.value, items = bytearray(memorySize.CALLSTACK.value))
LMIndex      = stack(sp = -1, na = 0, capacity = memorySize.LMINDEX.value, items = bytearray(memorySize.LMINDEX.value))
LMCount      = stack(sp = -1, na = 0, capacity = memorySize.LMCOUNT.value, items = bytearray(memorySize.LMCOUNT.value))
LMData       = registers(numRegisters = memorySize.LMDATA.value, items = bytearray(memorySize.LMDATA.value))
bTable       = [startBlock]

VM = PVM(data = data, RAM = RAM, callstack = callstack, LMIndex = LMIndex, LMCount = LMCount, LMData = LMData, instructions = instructions, blockTable = bTable)

#Loading instructions in memory
if len(sys.argv) < 2:
    print("Usage: python PVM.py file.bin")
    sys.exit(1)

with open(sys.argv[1], "rb") as file:
    binaryData = file.read()

if len(binaryData) > instructions.capacity:
    raise MemoryError("Instruction stack overflow")

instructions.items[:len(binaryData)] = binaryData
instructions.na = len(binaryData)
instructions.sp = 0

#VM before processing instructions
#printVM(VM)
#Processing instructions
while(1):
    opcode = readNextInstruction(VM.instructions, U8BI)
    match opcode:
        case OP.PUSH.value:
            Arg = readNextInstruction(VM.instructions, S32BI)
            stackPush(VM.data, Arg)
        case OP.ADD.value:
            X = stackPop(VM.data)
            Y = stackPop(VM.data)
            stackPush(VM.data, Y + X)
        case OP.MUL.value:
            X = stackPop(VM.data)
            Y = stackPop(VM.data)
            stackPush(VM.data, Y * X)
        case OP.SUB.value:
            X = stackPop(VM.data)
            Y = stackPop(VM.data)
            stackPush(VM.data, Y - X)            
        case OP.DIV.value:
            X = stackPop(VM.data)
            Y = stackPop(VM.data)
            stackPush(VM.data, cDiv(Y, X))
        case OP.MOD.value:
            X = stackPop(VM.data)
            Y = stackPop(VM.data)
            stackPush(VM.data, cMod(Y, X))
        case OP.AND.value:
            X = stackPop(VM.data)
            Y = stackPop(VM.data)
            stackPush(VM.data, Y and X)                    
        case OP.XOR.value:
            X = stackPop(VM.data)
            Y = stackPop(VM.data)
            stackPush(VM.data, Y ^ X)
        case OP.SHL.value:
            X = stackPop(VM.data)
            Y = stackPop(VM.data)
            stackPush(VM.data, to_i32(vFit(Y << X, S32BI)))
        case OP.SHR.value:
            X = stackPop(VM.data)
            Y = stackPop(VM.data)
            unsigned = Y & 0xFFFFFFFF 
            stackPush(VM.data, to_i32(vFit(Y >> X, S32BI)))
        case OP.OR.value:
            X = stackPop(VM.data)
            Y = stackPop(VM.data)
            stackPush(VM.data, Y or X)
        case OP.STORE.value:
            adrr = readNextInstruction(VM.instructions, U8BI)
            sv = stackPop(VM.data)
            registerStore(VM.RAM, sv, adrr, S32BI)
        case OP.LOAD.value:
            adrr = readNextInstruction(VM.instructions, U8BI)
            v = registerLoad(VM.RAM, adrr, S32BI)
            stackPush(VM.data, v)
        case OP.LSTORE.value:
            adrr = readNextInstruction(VM.instructions, U8BI)
            sv = stackPop(VM.data)
            localMemoryStore(VM, sv, adrr, S32BI)
        case OP.LLOAD.value:
            adrr = readNextInstruction(VM.instructions, U8BI)
            v = localMemoryLoad(VM, adrr, S32BI)
            stackPush(VM.data, v)
        case OP.ISTORE.value:
            adrr = stackPop(VM.data)
            v = stackPop(VM.data)
            registerStore(VM.RAM, v, adrr, S32BI)
        case OP.ILOAD.value:
            adrr = stackPop(VM.data)
            v = registerLoad(VM.RAM, adrr, S32BI)
            stackPush(VM.data, v)
        case OP.STORE8.value:
            adrr = stackPop(VM.data)
            v = stackPop(VM.data)
            v = vFit(v, U8BI)
            registerStore(VM.RAM, v, adrr, U8BI)
        case OP.LOAD8.value:
            adrr = stackPop(VM.data)
            v = registerLoad(VM.RAM, adrr, U8BI)
            stackPush(VM.data, v)
        case OP.ALLOC.value:
            size = stackPop(VM.data)
            adrr = heapAlloc(VM.blockTable, size)
            stackPush(VM.data, adrr)
        case OP.FREE.value:
            adrr = stackPop(VM.data)
            heapFree(VM.blockTable, adrr)
        case OP.EQ.value:
            X = stackPop(VM.data)
            Y = stackPop(VM.data)
            stackPush(VM.data, Y == X)
        case OP.LT.value:
            X = stackPop(VM.data)
            Y = stackPop(VM.data)
            stackPush(VM.data, Y < X)
        case OP.GT.value:
            X = stackPop(VM.data)
            Y = stackPop(VM.data)
            stackPush(VM.data, Y > X)
        case OP.JMP.value:
            adrr = readNextInstruction(VM.instructions, U8BI)

            if(adrr > VM.instructions.capacity):
                raise ValueError(f"Trying to jump to an instruction({adrr}) outside of instruction set")
            
            VM.instructions.sp = adrr
        case OP.JZ.value:
            adrr = readNextInstruction(VM.instructions, U8BI)
            
            if(adrr > VM.instructions.capacity):
                raise ValueError(f"Trying to jump to an instruction({adrr}) outside of instruction set")
            
            condition = stackPop(VM.data)
            if condition == 0:
                VM.instructions.sp = adrr
        case OP.CALL.value:
            adrr = readNextInstruction(VM.instructions, U8BI)
                        
            if(adrr > VM.instructions.capacity):
                raise ValueError(f"Trying to call an instruction({adrr}) outside of instruction set")

            stackPush(VM.callstack, VM.instructions.sp)
            VM.instructions.sp = adrr
        case OP.ENTER.value:
            count = readNextInstruction(VM.instructions, U8BI)
            localMemoryAllocate(VM, count, S32BI)
        case OP.SYSCALL.value:
            syscallID = stackPop(VM.data)
            match syscallID:
                case syscallTable.WRITE_INT.value:
                    v = stackPop(VM.data)
                    print(v)
                case syscallTable.READ_INT.value:
                    v = int(input())
                    stackPush(VM.data, v)
                case syscallTable.TIME_MS.value:
                    tNow = time.monotonic()
                    elapsed = int((tNow - tStart) * 1000)
                    stackPush(VM.data, elapsed)
                case syscallTable.DUMP_MEMORY.value:
                    l = stackPop(VM.data)
                    adrr = stackPop(VM.data)

                    if l < 0 or adrr < 0 or adrr + l > memorySize.REGISTERS.value:
                        raise IndexError(f"Invalid dump l({l}) or adrr({adrr})")

                    b = VM.RAM.items[adrr : adrr + l]
                    print(b)
                case syscallTable.WRITE_CHAR.value:
                    v = stackPop(VM.data)
                    if not (0 <= v or v <= 255):
                        raise IndexError (f"Invalid ascii code {v}")
                    print(chr(v), end="")
                case _:
                    raise ValueError(f"Unknown syscall - {syscallID}")
            
        case OP.RET.value:
            stackPop(VM.LMCount)
            stackPop(VM.LMIndex)
            rAdrr = stackPop(VM.callstack)
            VM.instructions.sp = rAdrr
        case OP.PRINT.value:
            print("PVM has something to tell you - ", stackPop(VM.data))
        case OP.HALT.value:
            print("Halt reached. VM finished execution")
            break
        case _:
            raise SyntaxError(f"Unknown OP {opcode}, isp - {VM.instructions.sp}")
        
#VM after processing instructions
printVM(VM)