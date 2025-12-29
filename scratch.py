
x = ['hi',2,3,5,6,7,3]

n = enumerate(x)
array = []

for i,num in n:
    array.append({i:num})
    # print(array)

d = {'hi':32,'hello':34,'test':87}
array += d
print(array)