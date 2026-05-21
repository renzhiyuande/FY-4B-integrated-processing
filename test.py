#from typing import

def find(nums, target):
    n = len(nums)
    m = len(nums[0])
    row = 0
    col = m-1
    while row < n and col >=0:
        if nums[row][col] == target:
            return True
        elif nums[row][col] >target:
            col -= 1
        else:
            row += 1
    return False

nums = [
[1,2,8,9],
[2,4,9,12],
[4,7,10,13],
[6,8,11,15]
]
target = 3
print(find(nums, target))


