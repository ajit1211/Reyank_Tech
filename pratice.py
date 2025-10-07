# # array = [1,2,3,2,3,4,4,5,6]
# # print(set(array))

# # name = "paap"
# # new_name = name[::-1]
# # print(new_name)

# # num =6
# # for i in range(1,num + 1):
# #     for j in range(1,i+1):
# #         print(i,end=" ")
# #     print()
# # def addition(num1,num2):
# #     return num1 + num2
# # num1 = int(input("Enter First Number : "))
# # num2 = int(input("Enter Second Number : "))
# # print(addition(num1,num2))

# # for i in range(101):
# #     print(i,end=" ")
# # practice_questions.py

# # 1. Reverse a String
# def reverse_string(s):
#     result = ""
#     for char in s:
#         result = char + result
#     return result

# print("1. Reverse String:", reverse_string("hello"))


# # 2. Find the Largest Number
# def find_largest(nums):
#     largest = nums[0]
#     for n in nums:
#         if n > largest:
#             largest = n
#     return largest

# print("2. Largest Number:", find_largest([10, 25, 3, 99, 45]))


# # 3. Palindrome Check
# def is_palindrome(num):
#     return str(num) == str(num)[::-1]

# print("3. Palindrome Check (121):", is_palindrome(121))
# print("3. Palindrome Check (123):", is_palindrome(123))


# # 4. Fibonacci Series
# def fibonacci(n):
#     a, b = 0, 1
#     series = []
#     for _ in range(n):
#         series.append(a)
#         a, b = b, a + b
#     return series

# print("4. Fibonacci Series:", fibonacci(10))


# # 5. Count Vowels in a String
# def count_vowels(s):
#     vowels = "aeiouAEIOU"
#     count = 0
#     for char in s:
#         if char in vowels:
#             count += 1
#     return count

# print("5. Vowel Count:", count_vowels("Hello World"))


# # 6. Sum of Digits
# def sum_of_digits(n):
#     total = 0
#     while n > 0:
#         total += n % 10
#         n //= 10
#     return total

# print("6. Sum of Digits (123):", sum_of_digits(123))


# # 7. Factorial (Recursion)
# def factorial(n):
#     if n == 0 or n == 1:
#         return 1
#     return n * factorial(n - 1)

# print("7. Factorial (5):", factorial(5))


# # 8. Even and Odd Numbers
# def even_odd(nums):
#     even = []
#     odd = []
#     for n in nums:
#         if n % 2 == 0:
#             even.append(n)
#         else:
#             odd.append(n)
#     return even, odd

# evens, odds = even_odd([1, 2, 3, 4, 5, 6, 7])
# print("8. Even Numbers:", evens)
# print("8. Odd Numbers:", odds)


# # 9. Remove Duplicates from List
# def remove_duplicates(lst):
#     result = []
#     for item in lst:
#         if item not in result:
#             result.append(item)
#     return result

# print("9. Remove Duplicates:", remove_duplicates([1, 2, 2, 3, 4, 4, 5]))


# # 10. FizzBuzz Problem
# def fizzbuzz(n):
#     output = []
#     for i in range(1, n + 1):
#         if i % 3 == 0 and i % 5 == 0:
#             output.append("FizzBuzz")
#         elif i % 3 == 0:
#             output.append("Fizz")
#         elif i % 5 == 0:
#             output.append("Buzz")
#         else:
#             output.append(str(i))
#     return output

# print("10. FizzBuzz (1–20):", fizzbuzz(20))


# def print_with_name(nums):
#     seen = set()
#     result = []
#     for n in nums:
#         if n in seen:
#             result.append("Ajit")  # replace duplicate with your name
#         else:
#             result.append(str(n))
#             seen.add(n)
#     return ", ".join(result)

# # Example
# numbers = [1, 2, 3, 4, 3, 5, 2, 6, 7]
# print(print_with_name(numbers))


# name = "AJIT"
# while True:
#     array = input("ENTER YOUR NAME : ")
#     if array.upper() == name:
#         print(" You Enter Perfect name WOW")
#         break
#     print("Try again")

# name = "AJIT"

# while True:
#     user_input = input("ENTER YOUR NAME  : ")
#     if user_input.strip().upper() == name:
#         print("You entered the perfect name! WOW")
#         break
#     print("Try again")


