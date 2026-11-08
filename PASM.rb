if ARGV.size != 1
    puts "Usage: ruby PASM.rb <filePath>"
    exit
end

filePath = ARGV[0]
binPath = filePath.sub(/\.[^.\/\\]+$/, ".bin")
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

binaryArray = Array.new

puts "parsed OPs"
tokens.each_with_index do |token, index|
    if skipNext
        skipNext = false
        next
    end

    case token
    when "push"
        value = tokens[index + 1].to_i
        puts "push #{value}"

        binaryArray.push(0x01)
        binaryArray.concat([value].pack("l>").bytes)
        
        skipNext = true
    
    when "add"
        puts "add"
        binaryArray.push(0x0A)
    when "print"
        puts "print"
        binaryArray.push(0xFE)
    else
        puts "Unknown token #{token}"
    end
end

binaryData = binaryArray.pack('C*')
puts ""
puts "Binary array"
p binaryArray
puts ""
puts "Binary data"
p binaryData
File.binwrite(binPath, binaryData)