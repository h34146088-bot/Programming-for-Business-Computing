list = []
for i in range (1,7):
    if(i % 3 == 0 and i % 2 == 0):
        list.append("AB")
    elif(i % 2 == 0):
        list.append("A")
    elif (i % 3 == 0):
        list.append("B")
    else:
        list.append(i)
print(list)