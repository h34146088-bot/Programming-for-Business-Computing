Array = [3,4,5,1,2]
for i in range(0,len(Array)):
    min = Array[i]
    for j in range(i+1,len(Array)):
        if Array[j] < min:
            min = Array[j]
            Array[j] = Array[i]
            Array[i] = min
print(Array)
