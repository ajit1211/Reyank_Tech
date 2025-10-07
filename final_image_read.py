# # # print("Hello, World!")
# # # name = "hello world"
# # # type_your_name = input("Enter Name :")
# # # if name == type_your_name:
# # # 	print("Good Name",type_your_name)
# # # else:
# # # 	print("Try Again")
	

# # # array = [1,2,3,4,5,6]
# # # print(array)
# # # array[5]=6
# # # array.append(7)
# # # array.extend(str(9))
# # # array.insert(8,10)
# # # array.pop()
# # # # array.clear()
# # # array.count(7)
# # # array.remove('9')
# # # print(array)


# # n = 5
# # while True:
# #     num = int(input("Enter any Number between 1 to 5: "))
# #     if n == num:
# #         print("🎉 Wow! You found the lucky number!")
# #         break
# #     else:
# #         print("❌ Try again...")



















# def addition(num1,num2):
#     return num1 + num2
# def subtraction(num1,num2):
#     return num1 - num2
# def multiple(num1,num2):
#     return num1 * num2
# def division(num1, num2):
#     if num2 == 0:   # handle divide by zero
#         return "❌ Cannot divide by zero"
#     return num1 / num2

# num1 = int(input("Enter First Number :"))
# num2 = int(input("Enter Second Number :"))
# operation = input("Choose operation (+, -, *, /):")
# if operation == "+":
#     print(addition(num1,num2))
# elif operation == "-":
#     print(subtraction(num1,num2))
# elif operation == "*":
#     print(multiple(num1,num2))
# elif operation == "/":
#     print(division(num1,num2))
# else:
#     print("Invalid operation")

n = int(input("Enter Number :"))
for i in range(n,0,-1):
    for j in range(1,i+1):
        print(j,end=" ")
    print()