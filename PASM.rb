require 'pathname'

if ARGV.size != 1
    puts "Usage: ruby PASM.rb <filePath>"
    exit
end

filePath = ARGV[0]
binPath = Pathname.new(filePath).sub_ext('.bin')
tokens = Array.new

begin
text = File.read(filePath)

rescue Errno::ENOENT
    puts "File not found!"

rescue Errno::EACCES
    puts "Access denied!"
end

tokens = text.split
skipNext = false
opNumber = 0
binaryArray = Array.new
missingLabels = Array.new
labels = Array.new

puts "parsed OPs"
tokens.each_with_index do |token, index|
    if skipNext
        skipNext = false
        next
    end

    case token
    when "push"
        value = tokens[index + 1].to_i
        puts "#{opNumber}: #{token} #{value}"
        binaryArray.push(0x01)
        binaryArray.concat([value].pack("l<").bytes)
        
        skipNext = true
        opNumber += 1
    when "add"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0x0A)
        opNumber += 1
    when "mul"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0x0C)
        opNumber += 1
    when "sub"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0x0D)
        opNumber += 1
    when "div"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0x0E)
        opNumber += 1
    when "mod"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0x0F)
        opNumber += 1
    when "and"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0x10)
        opNumber += 1
    when "or"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0x11)
        opNumber += 1
    when "xor"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0x12)
        opNumber += 1
    when "shl"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0x13)
        opNumber += 1
    when "shr"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0x14)
        opNumber += 1
    when "store"
        value = tokens[index + 1].to_i
        if value > 255 then exit(1) end
        puts "#{opNumber}: #{token} #{value}"
        binaryArray.push(0x20)
        binaryArray.push([value].pack("l<").bytes[0])

        skipNext = true
        opNumber += 1
    when "load"
        value = tokens[index + 1].to_i
        if value > 255 then exit(1) end
        puts "#{opNumber}: #{token} #{value}"
        binaryArray.push(0x21)
        binaryArray.push([value].pack("l<").bytes[0])

        skipNext = true
        opNumber += 1
    when "lstore"
        value = tokens[index + 1].to_i
        if value > 255 then exit(1) end
        puts "#{opNumber}: #{token} #{value}"
        binaryArray.push(0x22)
        binaryArray.push([value].pack("l<").bytes[0])

        skipNext = true
        opNumber += 1
    when "lload"
        value = tokens[index + 1].to_i
        if value > 255 then exit(1) end
        puts "#{opNumber}: #{token} #{value}"
        binaryArray.push(0x23)
        binaryArray.push([value].pack("l<").bytes[0])

        skipNext = true
        opNumber += 1
    when "istore"
        puts "#{opNumber}: #{token} #{value}"
        binaryArray.push(0x24)
        opNumber += 1
    when "iload"
        puts "#{opNumber}: #{token} #{value}"
        binaryArray.push(0x25)
        opNumber += 1
    when "store8"
        puts "#{opNumber}: #{token} #{value}"
        binaryArray.push(0x26)
        opNumber += 1
    when "load8"
        puts "#{opNumber}: #{token} #{value}"
        binaryArray.push(0x27)
        opNumber += 1
    when "alloc"
        puts "#{opNumber}: #{token} #{value}"
        binaryArray.push(0x2E)
        opNumber += 1
    when "free"
        puts "#{opNumber}: #{token} #{value}"
        binaryArray.push(0x2F)
        opNumber += 1
    when "eq"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0x30)
        opNumber += 1
    when "lt"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0x31)
        opNumber += 1
    when "gt"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0x32)
        opNumber += 1
    when "jmp"
        value = tokens[index + 1]
        if value[0] == '.' then
            puts "#{opNumber}: #{token} #{value}"
            binaryArray.push(0x40)    
            missingLabels << {position: binaryArray.length, label: value}
            binaryArray.push(0x00)
        else
            if value.to_i > 255 then exit(1) end
            puts "#{opNumber}: #{token} #{value}"
            binaryArray.push(0x40)    
            binaryArray.push([value.to_i].pack("l<").bytes[0])
        end

        skipNext = true
        opNumber += 1
    when "jz"
        value = tokens[index + 1]
        if value[0] == '.' then
            puts "#{opNumber}: #{token} #{value}"
            binaryArray.push(0x41)    
            missingLabels << {position: binaryArray.length, label: value}
            binaryArray.push(0x00)
        else
            if value.to_i > 255 then exit(1) end
            puts "#{opNumber}: #{token} #{value}"
            binaryArray.push(0x41)    
            binaryArray.push([value.to_i].pack("l<").bytes[0])
        end
        
        skipNext = true
        opNumber += 1
    when "call"
        value = tokens[index + 1]
        if value[0] == '.' then
            puts "#{opNumber}: #{token} #{value}"
            binaryArray.push(0x42)    
            missingLabels << {position: binaryArray.length, label: value}
            binaryArray.push(0x00)
        else    
            if value.to_i > 255 then exit(1) end
            puts "#{opNumber}: #{token} #{value}"
            binaryArray.push(0x42)    
            binaryArray.push([value.to_i].pack("l<").bytes[0])
        end
        skipNext = true
        opNumber += 1
    when "ret"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0x43)
        opNumber += 1
    when "enter"
        value = tokens[index + 1].to_i
        if value > 255 then exit(1) end
        puts "#{opNumber}: #{token} #{value}"
        binaryArray.push(0x44)
        binaryArray.push([value].pack("l<").bytes[0])

        skipNext = true
        opNumber += 1
    when "syscall"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0x50)
        opNumber += 1
    when "print"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0xFE)
        opNumber += 1
    when "halt"
        puts "#{opNumber}: #{token}"
        binaryArray.push(0xFF)
        opNumber += 1
    else
        if(token.start_with?(".") && token.end_with?(":")) then 
            puts "Label #{token}(#{opNumber})" 
            if(labels.find{|l| l[:name] == token.delete_suffix(":")} != nil) then raise "Label redefinition #{token}" end
            labels << {name: token.delete_suffix(":"), jmpAdress: binaryArray.length} 
        else 
            puts "Unknown token #{token}"
            exit(1)
        end
    end
end

missingLabels.each do |mLabel|
    label = labels.find{|l| l[:name] == mLabel[:label]}

    if label.nil?
        raise "Unknown label #{mLabel[:label]}"
    end

    binaryArray[mLabel[:position]] = label[:jmpAdress]
end

puts ""
puts "labels"
p labels
binaryData = binaryArray.pack('C*')
puts ""
puts "Binary array"
p binaryArray
puts ""
puts "Binary data"
p binaryData
File.binwrite(binPath, binaryData)