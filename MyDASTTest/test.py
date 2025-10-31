#测试1
a, b = 0, 1
n = 10
for i in range(n):
    if i == 0:
        print(f"Fibonacci number {i} is {a}")
    elif i == 1:
        print(f"Fibonacci number {i} is {b}")
    elif i > 1:
        a, b = b, a + b
        print(f"Fibonacci number {i} is {b}")

#测试2
text = "hello world hello python world"
word_count = {}

for word in text.split():
    if word in word_count:
        word_count[word] += 1
    else:
        word_count[word] = 1

for word, count in word_count.items():
    print(word, count)

#测试3
a=1
def is_prime(num):
    if num<=1:
        return False
    for i in range(2, int(num**0.5)+1):
        if num % i ==0:
            return False
    return True

def generate_primes(n):
    primes=[]
    num=2
    while len(primes)<n:
        if is_prime(num):
            primes.append(num)
        num+=1
    return primes

#测试4
class BankSystem:
    def __init__(self):
        self.user = {}

    def register(self, username, passwprd):
        if username in self.user:
            print("User already exists")
        elif username not in self.user:
            self.user[username] = {"password": passwprd, "balance": 0}
            print("User registered successfully")

    def login(self, username, password):
        if username in self.user and self.user[username]["password"] == password:
            return True
        elif username not in self.user or self.user[username]["password"] != password:
            print("Invalid username or password")
            return False

#测试5
a = 1
def is_prime(num):
    if num <= 1:
        return False
    for i in range(2, int(num ** 0.5) + 1):
        if num % i == 0:
            return False
    return True
def generate_primes(n):
    primes = []
    num = 2
    while len(primes) < n:
        if is_prime(num):
            primes.append(num)
        num += 1
    return primes
def main():
    n = 10
    primes = generate_primes(n)
    print(f"The first {n} prime numbers are: {primes}")

    for prime in primes:
        if not is_prime(prime):
            print(f"{prime} is not a prime number")
        elif is_prime(prime):
            print(f"{prime} is a prime number")

#测试6
numbers=[34,12,56,78,23,89,10,45]

max_value=numbers[0]
min_value=numbers[0]

index=0
while index<len(numbers):
    number=numbers[index]
    if number>max_value:
        max_value=number
    if number<min_value:
        min_value=number
    index=index+1
print("max value is",max_value)
print("min value is",min_value)

#测试7
def add(a,b):
    global x
    x=a+b
    return x

def main():
    x=10
    y=20
    result=add(x,y)
    print(result)
main()

#测试8
def outer_function():
    x=10
    def inner_function(a):
        global y
        y=a*2
        if y>20:
            z=y+10
            return z
        else:
            return y
    result=inner_function(x)
    print(result)

outer_function()

#测试9
def update_value(a):
    global x
    x=a*2
    return x

def main():
    global x
    x=10
    for i in range(5):
        if i%2==0:
            y=update_value(x)
            print(y)
        elif i%2!=0:
            z=x+1
            print(z)
main()

#测试10
class Calculator:
    def __init__(self,x):
        self.x=x
    def add(self,y):
        global z
        z=self.x+y
        return z

def main():
    global z
    z=10
    calc=Calculator(5)
    result=calc.add(10)
    print(result)
main()

#测试11
def process_data(data):
    results=[]
    for item in data:
        if item >5:
            x=item*2
            results.append(x)
        elif item <5:
            y=item+1
            results.append(y)
    return results
def main():
    data=[1,2,3,4,5,6,7,8,9,10]
    results=process_data(data)
    print(results)
main()

#测试12
def factorial(n):
    if n==0:
        return 1
    elif n>0:
        return n*factorial(n-1)

def main():
    result = factorial(a)
    print(result)
main()

#测试13
def is_even(n):
    return n%2==0
def process_numbers(numbers):
    even_sum=0
    odd_sum=0
    for number in numbers:
        if is_even(number):
            even_sum+=number
        elif not is_even(number):
            odd_sum+=number
    return even_sum,odd_sum
def main():
    numbers=[1,2,3,4,5,6,7,8,9,10]
    even_sum,odd_sum=process_numbers(numbers)
    print(f"Sum of even numbers: {even_sum}")
    print(f"Sum of odd numbers: {odd_sum}")

#测试14
class FactorialCalculator:
    def __init__(self,n):
        self.n=n
    def factorial(self,n=None):
        if n is None:
            n=self.n
        if n==0:
            return 1
        elif n>0:
            return n*self.factorial(n-1)
def main():
    calculator=FactorialCalculator(5)
    result=calculator.factorial()
    print(result)

#测试15
global_var=0
class Counter:
    def __init__(self,start=0):
        self.count=start
    def increment(self,amount=1):
        global global_var
        global_var+=amount
        self.count+=amount
        return self.count

def main():
    counter=Counter(10)
    result1=counter.increment(5)
    result2=counter.increment(10)
    print(result1,result2,global_var)
main()

#测试16
class MathOperations:
    def __init__(self,a,b):
        self.a=a
        self.b=b
    def calculate(self):
        def add(x,y):
            return x+y
        def subtract(x,y):
            return x-y
        result_add=add(self.a,self.b)
        result_sub=subtract(self.a,self.b)
        return result_add,result_sub
def main():
    math_ops= MathOperations(10,5)
    result_add, result_sub=math_ops.calculate()
    print("Addition:",result_add)

#测试17
def insertion_sort(arr):
    for i in range(1,len(arr)):
        key=arr[i]
        j=i-1
        while j>=0 and key < arr[j]:
            arr[j+1]=arr[j]
            j-=1
        arr[j+1]=key
    return arr
arr=[12,11,13,5,6]
sorted_arr=insertion_sort(arr)
print(sorted_arr)

#测试18
def bubble_sort(arr):
    n=len(arr)
    for i in range(n):
        for j in range(0,n-i-1):
            if arr[j]>arr[j+1]:
                arr[j],arr[j+1]=arr[j+1],arr[j]
    return arr

arr=[1,2,3,4,5,6,7,8,9,10]
sorted_arr=bubble_sort(arr)
print(sorted_arr)

#测试19
def selection_sort(arr):
    n=len(arr)
    for i in range(n):
        min_idx=i
        for j in range(i+1,n):
            if arr[j]<arr[min_idx]:
                min_idx=j
        arr[i],arr[min_idx]=arr[min_idx],arr[i]
    return arr
arr=[1,2,3,4,5,6,7,8,9,10]
sorted_arr=selection_sort(arr)
print(sorted_arr)

#测试20
a=20
global_var=10

class MyClass:
    def __init__(self, x):
        self.x = x

    def multiply(self, y):
        return self.x * y

    def nested_method(self,z):
        return self.multiply(z)+5

    def add_global(self):
        global global_var
        global_var+=self.x

def process_data(data):
    result = []
    index = 0
    while index < len(data):
        item=data[index]
        if item>5:
            temp=MyClass(item)
            if item>5:
                temp=MyClass(item)
                sub_result=[]
                for i in range(5):
                    sub_result.append(temp.nested_method(i))
                result.append(sub_result)
        elif item==5:
            result.append(item*10)
        elif item<5:
            result.append(item+10)
        index+=1
    return result

def main():
    data=[1,5,10,15]
    processed=process_data(data)
    print(processed)
    print(global_var)

#测试21
def merge(left,right):
    result=[]
    i=j=0
    while i<len(left) and j <len(right):
        if left[i]<right[j]:
            result.append(left[i])
            i+=1
        elif right[j]<left[i]:
            result.append(right[j])
            j+=1
    result.extend(left[i:])
    result.extend(right[j:])
    return result
print(merge_sort([1,2,3,4,5,6,7,8,9]))

#测试22
def quick_sort(arr):
    if len(arr)<=1:
        return arr
    pivot=arr[len(arr)//2]
    left=[x for x in arr if x<pivot]
    right=[x for x in arr if x>pivot]
    middle=[x for x in arr if x==pivot]
    return quick_sort(left)+middle+quick_sort(right)

arr=[1,2,3,4,5,6,7,8,9,10]
sorted_arr=quick_sort(arr)
print(sorted_arr)

#测试23
def heapify(arr,n,i):
    largest=i
    left=2*i+1
    right=2*i+2
    if left<n and arr[i]<arr[left]:
        largest=left
    if largest!=i:
        arr[i],arr[largest]=arr[largest],arr[i]
        heapify(arr,n,largest)

#测试24
a=24
def bellman_ford(graph,source):
    n=len(graph)
    dist=[float('inf')]*n
    dist[source]=0
    parent=[None]*n

    for _ in range(n-1):
        for u in range(n):
            for v,weight in graph[u]:
                if dist[u]+weight<dist[v]:
                    dist[v]=dist[u]+weight
                    parent[v]=u

    for u in range(n):
        for v ,weight in graph[u]:
            if dist[u]+weight<dist[v]:
                print("Negative cycle detected")

    def reconstruct_path(end):
        path=[]
        while end is not None:
            path.append(end)
            end=parent[end]
        return path[::-1]

    return dist,reconstruct_path
graph=[[1,2],[1,3],[2,3],[3,4],[4,1]]
source=0
dist,reconstruct_path=bellman_ford(graph,source)
print(dist)

#测试25
def binary_search(arr,target):
    low=0
    high=len(arr)-1
    while low<=high:
        mid=(low+high)//2
        if arr[mid]==target:
            return mid
        elif arr[mid]<target:
            low=mid+1
        elif arr[mid]>target:
            high=mid+1
    return -1
arr=[1,2,3,4,5,6,7,8,9,10]
target=7
index=binary_search(arr,target)
print(index)

#测试26
def dfs(graph,start,visited=None):
    if visited is None:
        visited=set()
    visited.add(start)
    print(start,end='')
    for neighbor in graph[start]:
        if neighbor not in visited:
            dfs(graph,neighbor,visited)
graph={
    '5':['3','7'],
    '3':['2','4'],
    '7':['8'],
    '2':[],
}
dfs(graph,'5')

#测试27
from collections import deque
def bfs(graph,start):
    visited=set()
    queue=deque([start])
    visited.add(start)
    while queue:
        vertex=queue.popleft()
        print(vertex)
        for neighbor in graph[vertex]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)

graph={'a':['b','c']}
bfs(graph,'a')
#测试28
def fibonacci(n):
    if n<=1:
        return n
    dp=[0]*(n+1)
    dp[0],dp[1]=0,1
    for i in range(2,n+1):
        dp[i]=dp[i-1]+dp[i-2]
    return dp[n]

n=10
result=fibonacci(n)
print(result)
#测试29
a=29
def manacher(s):
    t="#".join('^{}$'.format(s))
    n=len(t)
    p=[0]*n
    center=right=0

    for i in range(1,n-1):
        if i<right:
            p[i]=min(right-i,p[2*center-i])

        while t[i+p[i]+1]==t[i-p[i]-1]:
            p[i]+=1

        if i+p[i]>right:
            center,right=i,i+p[i]

    max_len,center_index=max((n,i) for i,n in enumerate(p))
    start=(center_index-max_len+1)//2
    return s[start:start+max_len-1]

s="abccba"
print(manacher(s))
#测试30
def lcs(X,Y):
    m=len(X)
    n=len(Y)
    dp=[[0]*(n+1) for _ in range(m+1)]
    for i in range(1,m+1):
        for j in range(1,n+1):
            if X[i-1]==Y[j-1]:
                dp[i][j]=dp[i-1][j-1]+1
            elif dp[i-1][j]>dp[i][j-1]:
                dp[i][j]=max(dp[i-1][j],dp[i][j-1])
    lcs_seq=[]
    i,j=m,n
    while i>0 and j>0:
        if X[i-1]==Y[j-1]:
            lcs_seq.append(X[i-1])
            i-=1
            j-=1
        elif dp[i-1][j]>dp[i][j-1]:
            i-=1
        elif dp[i][j-1]>dp[i-1][j]:
            j-=1
X='AGGTACG'
Y='GTCAGGA'
result=lcs(X,Y)
print(result)
#测试31
def lis(nums):
    if not nums:
        return 0
    n=len(nums)
    dp=[1]*n
    for i in range(1,n):
        for j in range(i):
            if nums[i]>nums[j]:
                dp[i]=max(dp[i], dp[j]+1)
    return max(dp)
nums=[10,9,2,5,3,7,101,18]
result=lis(nums)
print(result)
#测试32
def permute(nums):
    def backtrack(path,remaining):
        if not remaining:
            result.append(path)
            return
        for i in range(len(remaining)):
            next_remaining=remaining[:i]+remaining[i+1:]
            backtrack(path+[remaining[i]],next_remaining)
    result=[]
    backtrack([],nums)
    return result
nums=[1,2,3]
permutations=permute(nums)
print(permutations)
#测试33
def knapsack(weights,values,capacity):
    n=len(weights)
    dp=[[0]*(capacity+1)for _i in range(n+1)]

    for i in range(1,n+1):
        for w in range(1,capacity+1):
            if weights[i-1]<=w:
                dp[i][w]=max(dp[i-1][w],values[i-1]+dp[i-1][w-weights[i-1]])
            elif weights[i-1]>w:
                dp[i][w]=dp[i-1][w]
    return dp[n][capacity]
weights=[1,2,3,4,5]
values=[1,2,3,4,5]
capacity=10
result=knapsack(weights,values,capacity)
print(result)
#测试34
from collections import defaultdict,deque
def topological_sort(graph):
    in_degree=defaultdict(int)
    for node in graph:
        for neighbor in graph[node]:
            in_degree[neighbor]+=1
    queue=deque([node for node in graph if in_degree[node]==0])
    result=[]

    while queue:
        node=queue.popleft()
        result.append(node)
        for neighbor in graph[node]:
            in_degree[neighbor]-=1
            if in_degree[neighbor]==0:
                queue.append(neighbor)
    if len(result)==len(graph):
        return result
    elif len(result)<len(graph):
        return "Cycle detected"
#测试35
def interval_scheduling(intervals):
    intervals.sort(key=lambda x: x[1])
    selected_intervals=[]
    end_time=0
    for interval in intervals:
        if interval[0]>=end_time:
            selected_intervals.append(interval)
            end_time=interval[1]
    return selected_intervals
intervals=[(1,3),(2,4),(3,5),(4,6),(5,7)]
result=interval_scheduling(intervals)
print(result)
#测试36
import heapq
def dijkstra(graph,start):
    distances={node:float('infinity') for node in graph}
    distances[start]=0
    priority_queue=[(0,start)]
    while priority_queue:
        current_distance,current_node=heapq.heappop(priority_queue)
        if current_distance>distances[current_node]:
            continue
        for neighbor,weight in graph[current_node].items():
            distance=current_distance+weight
            if distance<distances[neighbor]:
                distances[neighbor]=distance
                heapq.heappush(priority_queue,(distance,neighbor))
    return distances
#测试37
def floyd_warshall(graph):
    dist={node: {node: 0 for node in graph} for node in graph}
    for node in graph:
        dist[node][node]=0
        for neighbor,weight in graph[node].items():
            dist[node][neighbor]=weight
    for k in graph:
        for i in graph:
            for j in graph:
                if dist[i][k]+dist[k][j]<dist[i][j]:
                    dist[i][j]=dist[i][k]+dist[k][j]
    return dist
#测试38
def max_subarray_sum(nums):
    max_current=max_global=nums[0]
    for num in nums[1:]:
        max_current=max(num,max_current+num)
        max_global=max(max_global,max_current)

    return max_global
nums=[-2,1,-3,4,-1,2,1,-5,4]
result=max_subarray_sum(nums)
print(result)
#测试39
def preorder_traversal(root):
    if root is None:
        return []
    result=[]
    stack=[root]
    while stack:
        node = stack.pop()
        result.append(node.val)
        if node.right:
            stack.append(node.right)
        if node.left:
            stack.append(node.left)
    return result
#测试40
def inorder_traversal(root):
    if root is None:
        return []
    result=[]
    stack=[]
    current=root
    while current or stack:
        while current:
            stack.append(current)
            current=current.left
        current=stack.pop()
        result.append(current.val)
        current=current.right
    return result
#测试41
class TreeNode:
    def __init__(self,value=0,left=None,right=None):
        self.value=value
        self.left=left
        self.right=right
def max_depth(root):
    if root is None:
        return 0
    left_depth=max_depth(root.left)
    right_depth=max_depth(root.right)
    return max(left_depth,right_depth)+1
#测试42
def min_depth(root):
    if root is None:
        return 0
    if root.left is None and root.right is None:
        return 1
    if root.left is None:
        return min_depth(root.right) + 1
    if root.right is None:
        return min_depth(root.left) + 1
    return min(min_depth(root.left), min_depth(root.right)) + 1
#测试43
def all_paths(root):
    if root is None:
        return []
    path=[]
    stack=[(root,[str(root.value)])]
    while stack:
        node,path=stack.pop()
        if node.left is None and node.right is None:
            path.append('->'.join(path))
        if node.left:
            stack.append((node.left,path+[str(node.left.value)]))
        if node.right:
            stack.append((node.right,path+[str(node.right.value)]))
    return path
#测试44
def is_symmetric(root):
    if root is None:
        return True
    return is_mirror(root.left, root.right)
def is_mirror(t1,t2):
    if t1 is None and t2 is None:
        return True
    if t1 is None or t2 is None:
        return False
    return (t1.val==t2.val) and is_mirror(t1.right,t2.left) and is_mirror(t1.left,t2.right)
#测试45
from collections import deque
def level_order(root):
    if root is None:
        return []
    result=[]
    queue=deque([root])
    while queue:
        level=[]
        for _ in range(len(queue)):
            node =queue.popleft()
            level.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        result.append(level)
    return result
#测试46
class TreeNode:
    def __init__(self,val=0,left=None,right=None):
        self.val=val
        self.left=left
        self.right=right
def insert_into_bdt(root,val):
    if root is None:
        return TreeNode(val)
    if val<root.val:
        root.left=insert_into_bdt(root.left,val)
    elif val>root.val:
        root.right=insert_into_bdt(root.right,val)
    return root
#测试47
def delete_node(root,key):
    if root is None:
        return None
    if key<root.val:
        root.left=delete_node(root.left,key)
    elif key>root.val:
        root.right=delete_node(root.right,key)
    elif key==root.val:
        if root.left is None:
            return root.right
        elif root.rightt is None:
            return root.left
        elif root.left is not None and root.right is not None:
            min_larger_node=get_min(root.right)
            root.val=min_larger_node.val
            root.right=delete_node(root.right,min_larger_node.val)
    return root
def get_min(node):
    while node.left:
        node = node.left
    return node
#测试48
def diameter_of_binary_tree(root):
    def depth(node):
        if node is None:
            return 0
        left_depth=depth(node.left)
        right_depth=depth(node.right)
        nonlocal max_diameter
        max_diameter=max(max_diameter,left_depth+right_depth)
        return max(left_depth,right_depth)+1
    max_diameter=0
    depth(root)
    return max_diameter
#测试49
def invert_tree(root):
    if root is None:
        return None
    root.left,root.right=root.right,root.left
    invert_tree(root.left)
    invert_tree(root.right)
    return root
#测试50
def max_path_sum(root):
    def max_gain(node):
        if node is None:
            return 10
        left_gain=max(max_gain(node.left),0)
        rigth_gain=max(max_gain(node.right),0)
        price_newpath=node.val+left_gain+rigth_gain
        max_sum=max(max_sum,price_newpath)
        return node.val+max(left_gain,rigth_gain)
    max_sum=float('-inf')
    max_gain(root)
    return max_sum
#测试51
list=[1,2,3,4,5,6]
def binary_search(list, target):
    low = 0
    high = len(list) - 1
    while low <= high:
        mid = (low + high) // 2
        if list[mid] == target:
            return mid
        elif list[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1
print(binary_search(list, 3)) # Output: 2
#测试52
arr=[3,6,8,10,1,2,1]
def quick_sort(arr):
    if len(arr) <= 1:
        return arr
    elif len(arr)>1:
        pivot=arr[0]
        less,greater,equal=partition(arr,pivot)
        return quick_sort(less)+equal+quick_sort(greater)

def partition(arr,pivot):
    less=[]
    greater=[]
    equal=[]
    for element in arr:
        if element<pivot:
            less.append(element)
        elif element==pivot:
            equal.append(element)
        elif element>pivot:
            greater.append(element)
    return less,greater,equal
sorted_arr=quick_sort(arr)
#测试53
from collections import deque
def max_sliding_window(nums,k):
    if not nums:
        return []
    window=deque()
    result=[]
    for i,num in enumerate(nums):
        if window and window[0]<=i-k:
            window.popleft()
        while window and nums[window[-1]]<num:
            window.pop()
        window.append(i)
        if i>=k-1:
            result.append(nums[window[0]])
    return result
#测试54
def subarray_sum(nums,k):
    count=0
    current_sum=0
    prefix_sums={0:1}
    print(prefix_sums)
    for num in nums:
        if current_sum - k in prefix_sums:
            count+=prefix_sums[current_sum - k]
        if current_sum in prefix_sums:
            prefix_sums[current_sum]+=1
        elif current_sum not in prefix_sums:
            prefix_sums[current_sum]=1
    return count
#测试55
def rotate_array(nums,k):
    n=len(nums)
    k %=n
    reverse(nums,0,n-1)
    reverse(nums,0,k-1)
    reverse(nums,k,n-1)
def reverse(nums,start,end):
    while start<end:
        nums[start],nums[end]=nums[end],nums[start]
        start+=1
        end-=1
#测试56
def longest_palindromic_substring(s):
    if not s:
        return ""
    def expand_around_center(left, right):
        while left>=0 and right <len(s) and s[left] == s[right]:
            left -=1
            right +=1
        return s[left+1:right]
    longest = ""
    for i in range(len(s)):
        palindrome1=expand_around_center(i,i)
        palindrome2=expand_around_center(i,i+1)
        if len(palindrome1)>len(longest):
            longest=palindrome1
        if len(palindrome2)>len(longest):
            longest=palindrome2
    return longest
#测试57
def three_sum(nums):
    nums.sort()
    result=[]
    n=len(nums)
    for i in range(n-2):
        if i>0 and nums[i]==nums[i-1]:
            continue
        left,right=i+1,n-1
        while left<right:
            total=nums[i]+nums[left]+nums[right]
            if total<0:
                left+=1
            elif total>0:
                right-=1
            elif total==0:
                result.append([nums[i],nums[left],nums[right]])
                while left<right and nums[left]==nums[left+1]:
                    left+=1
                while left<right and nums[right]==nums[right-1]:
                    right-=1
                left+=1
                right-=1
    return result
#测试58
def longest_common_prefix(strs):
    if not strs:
        return ""
    prefix=strs[0]
    for string in strs[1:]:
        while string[:len(prefix)]!=prefix:
            prefix=prefix[:-1]
            if not prefix:
                return ""
    return prefix
#测试59
def spiral_matrix(matrix):
    if not matrix or not matrix[0]:
        return []
    result=[]
    rows,cols=len(matrix),len(matrix[0])
    top,bottom,left,right=0,rows-1,0,cols-1
    while top<=bottom and left<=right:
        for col in range(left,right+1):
            result.append(matrix[top][col])
        top+=1
        for row in range(top,bottom+1):
            result.append(matrix[row][right])
        if top<=bottom:
            for col in range(right,left-1,-1):
                result.append(matrix[bottom][col])
            bottom-=1
        if left <=right:
            for row in range(bottom,top-1,-1):
                result.append(matrix[row][left])
            left+=1
        return result
#测试60
def max_profit(prices):
    if not prices:
        return 0
    min_price=float('inf')
    max_profit=0
    for price in prices:
        if price<min_price:
            min_price=price
        elif price-min_price>max_profit:
            max_profit=price-min_price
    return max_profit
#测试61
from collections import Counter
def min_window_substring(s,t):
    if not s or not t:
        return ""
    dict_t=Counter(t)
    required=len(dict_t)
    formed=0
    window_counts=Counter()
    l,r=0,0
    ans=float('inf'),None,None
    while r<len(s):
        character=s[r]
        window_counts[character]+=1
        if r-1+1<ans[0]:
            ans=(r-l+1,l,r)
        window_counts[character]-=1
        if character in dict_t and window_counts[character]<dict_t[character]:
            formed-=1
        l+=1
    r+=1
    return ans
#测试62
def permutations(s):
    def backtrack(path,used):
        if len(path)==len(s):
            result.append(''.join(path))
            return
        for i in range(len(s)):
            if used[i]:
                continue
            if i>0 and s[i]==s[i-1] and not used[i-1]:
                continue
            path.append(s[i])
            used[i]=True
            backtrack(path,used)
            used[i]=False
            path.pop()
    s=sorted(s)
    result=[]
    used=[False]*len(s)
    backtrack([],used)
    return result
#测试63
from collections import deque
class TreeNode:
    def __init__(self,val=0,left=None,Right=None):
        self.val=val
        self.left=left
        self.right=Right
def level_order(root):
    if not root:
        return[]
    result=[]
    queue=deque([root])
    while queue:
        level=[]
        for _ in range(len(queue)):
            node=queue.popleft()
            level.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        result.append(level)
        return result
#测试64
def max_subarray_sum(nums):
    if not nums:
        return 0
    max_sum=float('-inf')
    current_sum=0
    for num in nums:
        current_sum=max(num,current_sum+sum)
        max_sum=max(max_sum,current_sum)
    return max_sum
#测试65
def rotate_matrix(matrix):
    n=len(matrix)
    for layer in range(n//2):
        first,last=layer,n-layer-1
        for i in range(first,last):
            offset=i-first
            top=matrix[first][i]
            matrix[first][i]=matrix[last-offset][first]
            matrix[last-offset][first]=matrix[last][last-offset]
            matrix[last][last-offset]=matrix[i][last]
            matrix[i][last]=top
#测试66
class ListNode:
    def __init__(self,val=0,next=None):
        self.val=val
        self.next=next

def merge_two_list(l1,l2):
    dummy=ListNode()
    current=dummy
    while l1 and l2:
        if l1.val<l2.val:
            current.next=l1
            l1=l1.next
        elif l2.val<l1.val:
            current.next=l2
            l2=l2.next
        if l1:
            current.next=l1
        elif l2:
            current.next=l2
        return dummy.next
#测试67
def is_valid(s):
    stack=[]
    bracket_map={')':'(','}':'{',']':'['}
    for char in s:
        if char in bracket_map.values():
            stack.append(char)
        elif char in bracket_map.keys():
            if not stack or stack.pop()!=bracket_map[char]:
                return False
        elif char.isalpha():
            return False
    return not stack
#测试68
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next
def add_two_numberss(l1,l2):
    dummy=ListNode()
    current=dummy
    carry=0
    while l1 or l2 or carry:
        val1=l1.val if l1 else 0
        val2=l2.val if l2 else 0
        total=val1+val2+carry
        carry=total//10
        current.next=ListNode(total%10)
        current=current.next
        if l1:
            l1=l1.next
        if l2:
            l2=l2.next
    return dummy.next
#测试69
def subsets(nums):
    def backtrack(start,path):
        result.append(path[:])
        for i in range(start,len(nums)):
            path.append(nums[i])
            backtrack(i+1,path)
            path.pop()
    result=[]
    backtrack(0,[])
    return result
#测试70
def combination_sum(candidates,target):
    def backtrack(start,path,target):
        if target==0:
            result.append(path[:])
            return
        if target<0:
            return
        for i in range(start,len(candidates)):
            path.append(candidates[i])
            backtrack(i,path,target-candidates[i])
            path.pop()
    result=[]
    backtrack(0,[],target)
    return result
#测试71
def permute_unique(nums):
    def backtrack(path,options):
        if len(path)==len(nums):
            result.append(path[:])
            return
        for i in range(len(options)):
            if i >0 and options[i]==opions[i-1]:
                continue
            backtrack(path+[options[i]],options[:i]+options[i+1:])
    nums.sort()
    result=[]
    backtrack([],nums)
    return result
#测试72
def next_permutation(nums):
    n=len(nums)
    k,l=-1,0
    for i in range(n-2,-1,-1):
        if nums[i]<nums[i+1]:
            k=i
            break
    if k==-1:
        nums.reverse()
        return
    for i in range(n-1,k,-1):
        if nums[i]>nums[k]:
            l=i
            break
    nums[k],nums[l]=nums[l],nums[k]
    nums[k+1:]=reversed(nums[k+1:])
nums=[1,2,3]
next_permutation(nums)
#测试73
from collections import defaultdict,deque
def can_finish(num_courses,prerequisites):
    graph=defaultdict(list)
    indegree=[0]*num_courses
    for course,prereq in prerequisites:
        graph[prereq].append(course)
        indegree[course]+=1
    queue=deque([i for i in range(num_courses) if indegree[i]==0])
    visited=0
    while queue:
        course=queue.popleft()
        visited+=1
        for next_course in graph[course]:
            indegree[next_course]-=1
            if indegree[next_course]==0:
                queue.append(next_course)
    return visited==num_courses
#测试74
def quick_sort(arr):
    def partition(low,high):
        pivot=arr[high]
        i=low-1
        for j in range(low,high):
            if arr[j]<pivot:
                i+=1
                arr[i],arr[j]=arr[j],arr[i]
        arr[i+1],arr[high]=arr[high],arr[i+1]
        return i+1
    def quick_sort_recursive(low,high):
        if low<high:
            pi=partition(low,high)
            quick_sort_recursive(low,pi-1)
            quick_sort_recursive(pi+1,high)
    quick_sort_recursive(0,len(arr)-1)
#测试75
def heap_sort(arr):
    def heapify(arr,n,i):
        largest=i
        left=2*i+1
        right=2*i+2
        if left<n and arr[left]>arr[largest]:
            largest=left
        if right<n and arr[right]>arr[largest]:
            largest=right
        if largest!=i:
            arr[i],arr[largest]=arr[largest],arr[i]
            heapify(arr,n,largest)
    n=len(arr)
    for i in range(n//2-1,-1,-1):
        heapify(arr,n,i)
    for i in range(n-1,0,-1):
        arr[i],arr[0]=arr[0],arr[i]
        heapify(arr,i,0)
#测试76
def unique_paths(m,n):
    dp=[[1]*n for _ in range(m)]
    for i in range(1,m):
        for j in range(1,n):
            dp[i][j]=dp[i-1][j]+dp[i][j-1]
    return dp[m-1][n-1]
print(unique_paths(3,2))
#测试77
def solve_n_queens(n):
    def is_save(board,row,col):
        for i in range(col):
            if board[row][i]=='Q':
                return False
        for i,j in zip(range(row,-1,-1),range(col,-1,-1)):
            if board[i][j]=='Q':
                return False
        for i,j in zip(range(row,n,1),range(col,-1,-1)):
            if board[i][j]=='Q':
                return False
        return True
    def solve(board,col):
        if col>=n:
            solutions.append(board)
            return
        for i in range(n):
            if is_save(board,i,col):
                board[i][col]='Q'
                solve(board,col+1)
                board[i][col]='.'
#测试78
a=78
def rabin_krap(text,pattern):
    if not pattern or not text:
        return []
    p_len=len(pattern)
    t_len=len(text)
    prime=(101)
    mod=10**9+7
    hash_pattern=0
    hash_text=0
    h=1
    for i in range(p_len-1):
        h=(h*prime)%mod
    for i in range(p_len):
        hash_pattern=(prime*hash_pattern+ord(pattern[i]))%mod
        hash_text=(prime*hash_text+ord(text[i]))%mod
    result=[]
    for i in range(t_len-p_len+1):
        if hash_pattern==hash_text:
            if pattern==text[i:i+p_len]:
                result.append(i)
#测试79
def min_path_sum(grid):
    m,n=len(grid),len(grid[0])
    dp=[[0]*n for _ in range(m)]
    dp[0][0]=grid[0][0]
    for i in range(1,m):
        dp[i][0]=dp[i-1][0]+grid[i][0]
    for j in range(1,n):
        dp[0][j]=dp[0][j-1]+grid[0][j]
    for i in range(1,m):
        for j in range(1,n):
            dp[i][j]=grid[i][j]+min(dp[i-1][j],dp[i][j-1])
    return dp[m-1][n-1]
#测试80
from collections import deque
def shortest_path(graph,start,end):
    if start==end:
        return 0
    visited=set()
    queue=deque([(start,0)])
    while queue:
        node,dist=queue.popleft()
        if node==end:
            return dist
        if node not in visited:
            visited.add(node)
            for neighbor in graph[node]:
                queue.append((neighbor,dist+1))
    return -1
#测试81
def max_subarray_sum(nums):
    if not nums:
        return 0
    max_sum=current_sum=nums[0]
    for num in nums[1:]:
        current_sum=max(num,current_sum+num)
        max_sum=max(max_sum,current_sum)
    return max_sum
#测试82
def tarjan(graph):
    index_counter = 0
    stack=[]
    lowlink={}
    index={}
    result=[]
    def strongconnect(node):
        index[node] = index_counter[0]
        lowlink[node] = index_counter[0]
        index_counter[0]+=1
        stack.append(node)
        for successor in graph.get(node,[]):
            if successor not in index:
                strongconnect(successor)
                lowlink[node] = min(lowlink[node], lowlink[successor])
            elif successor in stack:
                lowlink[node]=min(lowlink[node], index[successor])
        if lowlink[node] == index[node]:
            component=[]
#测试83
def bad_char_huristic(pattern,size):
    bad_char=[-1]*256
    for i in range(size):
        bad_char[ord(pattern[i])]=i
    return bad_char
def boyer_moore(text,pattern):
    m=len(pattern)
    n=len(text)
    bad_char=bad_char_huristic(pattern,m)
    s=0
    occurrences=[]
    while s<=(n-m):
        j=m-1
        while j>=0 and pattern[j]==text[s+j]:
            j-=1
        if j<0:
            occurrences.append(s)
            s+=max(1,s+m-j-1)
        elif bad_char[ord(text[s+j])]<0:
            s+=m
    return occurrences
#测试84
def floyd_warshall(graph,n):
    dist=[[float('inf')]*n for _ in range(n)]
    for i in range(n):
        dist[i][i]=0
    for u,v,w in graph:
        dist[u][v]=w
    for k in range(n):
        for i in range(n):
            for j in range(n):
                dist[i][j]=min(dist[i][j],dist[i][k]+dist[k][j])
    return dist
#测试85
def move_zeros(nums):
    j=0
    for i in range(len(nums)):
        if nums[i]!=0:
            nums[j]=nums[i]
            j+=1
    for i in range(j,len(nums)):
        nums[i]=0
    return nums
#测试86
def edit_distance(str1,str2):
    m,n=len(str1),len(str2)
    dp=[[0]*(n+1) for _ in range(m+1)]
    for i in range(m+1):
        for j in range(n+1):
            if i==0:
                dp[i][j]=j
            elif j==0:
                dp[i][j]=i
            elif str1[i-1]==str2[j-1]:
                dp[i][j]=dp[i-1][j-1]
            elif str1[i-1]!=str2[j-1]:
                dp[i][j]=1+min(dp[i-1][j],dp[i][j-1],dp[i-1][j-1])
    return dp[m][n]
#测试87
def longest_palindromic_substring(s):
    n=len(s)
    dp=[[False]*n for _ in range(n)]
    max_length=1
    start=0
    for i in range(n):
        dp[i][i]=True
    for cl in range(2,n+1):
        for i in range(n-cl+1):
            j=i+cl-1
            if s[i]==s[j] and cl==2:
                dp[i][j]=True
            elif s[i]==s[j] and dp[i+1][j-1]:
                dp[i][j]=True
            if dp[i][j] and cl>max_length:
                max_length=cl
                start=i
    return s[start:start+max_length]
#测试88
def interval_scheduling(intervals):
    intervals.sort(key=lambda x: x[1])
    selected_intervals = []
    last_end_time=float('inf')
    for start,end in intervals:
        if start>=last_end_time:
            selected_intervals.append((start,end))
            last_end_time=end
    return selected_intervals
#测试89
from collections import deque,defaultdict
def topological_sort_kahn(graph):
    in_degree = defaultdict(int)
    for node in graph:
        for neighbor in graph[node]:
            in_degree[neighbor]+=1
    zero_in_degree=deque([node for node in graph if in_degree[node]==0])
    top_order=[]
    while zero_in_degree:
        node=zero_in_degree.popleft()
        top_order.append(node)
        for neighbor in graph[node]:
            in_degree[neighbor]-=1
            if in_degree[neighbor]==0:
                zero_in_degree.append(neighbor)
    if len(top_order)==len(graph):
        return top_order
#测试90
def gcd(a,b):
    while b:
        a,b=b,a%b
    return a
def extended_gcd(a,b):
    if a==0:
        return b,0,1
    gcd,x1,y1=extended_gcd(b%a,a)
    x=y1-(b//a)*x1
    y=x1
    return gcd,x,y
#测试91
def manachers_algorithm(s):
    t='#'.join(('^{}$'.format(s)))
    n=len(t)
    p=[0]*n
    center=right=0
    for i in range(1,n-1):
        if right>i:
            p[i]=min(right-i,p[2*center-i])
        while t[i+1+p[i]]==t[i-1-p[i]]:
            p[i]+=1
        if i+p[i]>right:
            center,right= i,p[i]
    max_len,center_index= max((n,x) for x,n in enumerate(p))
    start=(center_index-max_len+1)//2
    return s[start:start+max_len-1]
#测试92
def modular_exponentiation(a,b,m):
    result=1
    a=a%m
    while(b>0):
        if b &1:
            result=(result*a)%m
        b=b>>1
        a=(a*a)%m
    return result
#测试93
def build_suffix_array(s):
    n=len(s)
    suffixes=sorted([(s[i:],i) for i in range(n)])
    suffix_array=[suffix[i] for suffix,i in suffixes]
    return suffix_array
s="banana"
print(build_suffix_array(s))
#测试94
class DSU:
    def __init__(self,n):
        self.parent=list(range(n))
        self.size=[1]*n
    def find(self,x):
        if self.parent[x]!=x:
            self.parent[x]=self.find(self.parent[x])
        return self.parent[x]
    def union(self,x,y):
        rootX=self.find(x)
        rootY=self.find(y)
        if rootX!=rootY:
            if self.size[rootX]<self.size[rootY]:
                rootX,rootY=rootY,rootX
            self.parent[rootY]=rootX
            self.size[rootX]+=self.size[rootY]
    def connected(self,x,y):
        return self.find(x)==self.find(y)

dsu=DSU(5)
dsu.union(0,1)
dsu.union(1,2)
#测试95
def gaussian_eliination(A,b):
    n=len(A)
    for i in range(n):
        max_row=i
        for j in range(i+1,n):
            if abs(A[j][i])>abs(A[max_row][i]):
                max_row=j
        A[i],A[max_row]=A[max_row],A[i]
        b[i],b[max_row]=b[max_row],b[i]
        for j in range(i+1,n):
            factor=A[j][i]/A[i][i]
            for k in range(i,n):
                A[j][k]-=factor*A[i][k]
            b[j]=b[j]-factor*b[i]
    x=[0]*n
    for i in range(n-1,-1,-1):
        x[i]=b[i]
        for j in range(i+1,n):
            x[i]-=A[i][j]*x[j]
        x[i]/=A[i][i]
#测试96
def compute_lps(pattern):
    lps=[0]*len(pattern)
    length=0
    i=1
    while i < len(pattern):
        if pattern[i]==pattern[length]:
            length+=1
            lps[i]=length
            i+=1
        elif length!=0:
            length=lps[length-1]
    return lps
def kmp_search(text,pattern):
    lps=compute_lps(pattern)
    i=j=0
    results=[]
    while i < len(text):
        if pattern[j]==text[i]:
            i+=1
            j+=1
            if j == len(pattern):
                results.append(i-j)
                j=lps[j-1]
        elif j!=0:
            j=lps[j-1]
    return results
#测试97
def topological_sort_dfs(graph):
    visited=set()
    stack=[]
    def dfs(node):
        visited.add(node)
        for neighbor in graph[node]:
            if neighbor not in visited:
                dfs(neighbor)
        stack.append(node)
    for node in graph:
        if node not in visited:
            dfs(node)
    return stack[::-1]
#测试98
def rabin_krap(text,pattern,d=256,q=101):
    M=len(pattern)
    N=len(text)
    h=pow(d,M-1,q)
    p=0
    t=0
    result=[]
    for i in range(M):
        p=(p*d+ord(pattern[i]))%q
        t=(t*d+ord(text[i]))%q
    for s in range(N-M+1):
        if p==t:
            match=True
            for i in range(M):
                if pattern[i]!=text[s+i]:
                    match=False
                    break
            if match:
                result.append(s)
        if s<N-M:
            t=(d*(t-ord(text[s])*h)+ord(text[s+M]))%q
            if t<0:
                t=t+q
    return result
#测试99
def bellman_ford(graph,source):
    n=len(graph)
    dist=[float('inf')]*n
    dist[source]=0
    for _ in range(n-1):
        for u,v,w in graph:
            if dist[u]!=float('inf') and dist[u]+w<dist[v]:
                dist[v]=dist[u]+w
    for u,v,w in graph:
        if dist[u]!=float('inf') and dist[u]+w<dist[v]:
            return "Graph contains negative weight cycle"
    return dist
#测试100
def z_algorithm(s):
    n=len(s)
    z=[0]*n
    l,r=0,0
    for i in range(1,n):
        if i<=r:
            z[i]=min(r-i+1,z[i-l])
        while i+z[i]<n and s[z[i]]==s[i+z[i]]:
            z[i]+=1
        if i+z[i]-1>r:
            l,r=i,i+z[i]-1
    return z
#测试101
import heapq
def prim(graph, start):
    n=len(graph)
    mst=[]
    visited=[False]*n
    edges=[(0,start,None)]
    total_weight=0
    while edges:
        weight,u,prev=heapq.heappop(edges)
        if visited[u]:
            continue
        visited[u]=True
        if prev is not None:
            mst.append((u,prev,weight))
            total_weight+=weight
        for v,weight in graph[u]:
            if not visited[v]:
                heapq.heappush(edges,(weight,v,u))
    return mst,total_weight
#测试102
def euler_path(graph):
    degrees={node: len(edges) for node, edges in graph.items()}
    odd_degrees=[node for node,degree in degrees.items() if degree%2==1]
    if len(odd_degrees)>2:
        return None
    start_node=odd_degrees[0] if odd_degrees else list(graph.keys())[0]
    def dfs(node, path):
        while graph[node]:
            next_node = graph[node].pop()
            graph[next_node].remove(node)
            dfs(next_node, path)
    path=[]
    dfs(start_node, path)
    return path[::-1]
#测试103
def boyer_moore(text,pattern):
    def bad_character_heuristic(pattern):
        bad_char={}
        for i,char in enumerate(pattern):
            bad_char[char]=i
        return bad_char
    def good_suffix_heuristic(pattern):
        m=len(pattern)
        suffix=[0]*m
        prefix=[False]*m
        for i in range(m-1):
            j=i
            k=0
            while j >=0 and pattern[j]==pattern[m-1-k]:
                j-=1
                k+=1
                suffix[k]=j+1
            if j==-1:
                prefix[k]=True
        return suffix,prefix
#测试104
def ford_fulkerson(grapf,source,sink):
    def bfs(graph,source,sink,parent):
        visited=[False]*(len(graph))
        queue=[source]
        visited[source]=True
        while queue:
            u=queue.pop(0)
            for v,capacity in enumerate(graph[u]):
                if not visited[v] and capacity>0:
                    queue.append(v)
                    visited[v]=True
                    parent[v]=u
                    if v==sink:
                        return True
        return False
    parent=[-1]*(len(grapf))
    max_flow=0
    while bfs(grapf,source,sink,parent):
        path_flow=float('inf')
        s=sink
#测试105
def tarjan_scc(graph):
    index_counter=[0]
    stack=[]
    on_stack=set()
    indices={}
    low_links={}
    sccs=[]
    def strong_connect(node):
        indices[node]=index_counter[0]
        low_links[node]=index_counter[0]
        index_counter[0]+=1
        stack.append(node)
        on_stack.add(node)
        for neighbor in graph[node]:
            if neighbor not in indices:
                strong_connect(neighbor)
                low_links[node]=min(low_links[node],low_links[neighbor])
            elif neighbor in on_stack:
                low_links[node]=min(low_links[node],indices[neighbor])
        if low_links[node]==indices[node]:
            scc=[]
            while True:
                neighbor=stack.pop()
                on_stack.remove(neighbor)
                scc.append(neighbor)
                if neighbor==node:
                    break
            scc.append(scc)
    for node in graph:
        if node not in indices:
            strong_connect(node)
    return sccs
#测试106
class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end_of_word = False
class Trie:
    def __init__(self):
        self.root=TrieNode()
    def insert(self,word):
        node=self.root
        for char in word:
            if char not in node.children:
                node.children[char]=TrieNode()
            node=node.children[char]
        node.is_end_of_word=True
    def search(self,word):
        node=self.root
        for char in word:
            if char not in node.children:
                return False
            node=node.children[char]
        return node.is_end_of_word
    def starts_with(self,prefix):
        node=self.root
        for char in prefix:
            if char not in node.children:
                return False
            node=node.children[char]
        return True

trie=Trie()
trie.insert("apple")
trie.insert("app")
trie.insert("banana")
print(trie.search("apple")) # True
print(trie.search("app")) # True
print(trie.search("banana")) # True
print(trie.starts_with("app"))
#测试107
from collections import deque
def edmonds_karp(graph,source,sink):
    def bfs(graph,source,sink):
        visited=[False]*len(graph)
        queue=deque([source])
        visited[source]=True

        while queue:
            u=queue.popleft()
            for v,capacity in enumerate(graph[u]):
                if not visited[v] and capacity>0:
                    queue.append(v)
                    visited[v]=True
                    parent[v]=u
                    if v==sink:
                        return True
        return False
    parent=[-1]*len(graph)
    max_flow=0
    while bfs(graph,source,sink,parent):
        path_flow=float('Inf')
        s=sink
        while s!=source:
            path_flow=min(path_flow,graph[parent[s]][s])
            s=parent[s]
        max_flow+=path_flow
        v=sink
        while v!=source:
            u=parent[v]
            graph[u][v]-=path_flow
            v=parent[v]
    return max_flow
graph=[[0,16,13,0,0,0],[0,0,10,12,0,0],[0,4,0,0,14,0],[0,0,9,0,0,20],[0,0,0,7,0,4],[0,0,0,0,0,0]]
source=0
sink=5
print(edmonds_karp(graph,source,sink))
#测试108
class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))
        self.rank=[0]*n
    def find(self, x):
        if self.parent[x] != x:
            self.parent[x]=self.find(self.parent[x])
        return self.parent[x]
    def union(self, x, y):
        rootX=self.find(x)
        rootY=self.find(y)
        if rootX!=rootY:
            if self.rank[rootX]>self.rank[rootY]:
                self.parent[rootY]=rootX
            elif self.rank[rootX]<self.rank[rootY]:
                self.parent[rootX]=rootY
            elif self.rank[rootX]==self.rank[rootY]:
                self.parent[rootY]=rootX
                self.rank[rootX]+=1
def kruskal_mst(edges, n):
    edges.sort(key=lambda x: x[2])
    uf=UnionFind(n)
    mst=[]
    total_weight=0
    for u,v,weight in edges:
        if uf.find(u)!=uf.find(v):
            uf.union(u,v)
            mst.append((u,v,weight))
            total_weight+=weight
    return mst, total_weight
#示例
edges = [(0, 1, 2), (1, 2, 3), (2, 3, 4), (0, 3, 5), (0, 2, 6)]
n=5
mst, total_weight = kruskal_mst(edges, n)
print("最小生成树：", mst)
print("总权重：", total_weight)
#测试109
class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end_of_word = False
        self.fail= None
        self.output = []
class AhoCorasick:
    def __init__(self, patterns):
        self.root = TrieNode()
        self.build_trie(patterns)
        self.build_failure_links()
    def build_trie(self, patterns):
        for pattern in patterns:
            node=self.root
            for char in pattern:
                if char not in node.children:
                    node.children[char] = TrieNode()
                node = node.children[char]
            node.is_end_of_word = True
            node.output.append(pattern)
    def build_fail_links(self):
        from collections import deque
        queue = deque([self.root])
        for child in self.root.children.values():
            child.fail=self.root
            queue.append(child)
        while queue:
            node=queue.popleft()
            for char,child in node.children.items():
                fail_node=node.fail
                while fail_node is not None and char not in fail_node.children:
                    fail_node=fail_node.fail
                if fail_node is not None:
                    child.fail=fail_node.children[char]
                elif fail_node is None:
                    child.fail=self.root
                child.output.extend(child.fail.output)
                queue.append(child)
    def search(self, text):
        results=[]
        node=self.root
        for i,char in enumerate(text):
            while node is not None and char not in node.children:
                node=node.fail
            if node is None:
                node=self.root
            elif char in node.children:
                node=node.children[char]
                if node.is_end_of_word:
                    for pattern in node.output:
                        results.append((i-len(pattern)+1,pattern))
        return results
patterns = ["he", "she", "his", "hers"]
texxt="she is his"
ac=AhoCorasick(patterns)
print(ac.search(texxt))
#测试110
import heapq
def dijkstra(graph,source,potentials):
    n=len(graph)
    dist=[float('inf')]*n
    dist[source]=0
    pq=[(0,source)]
    while pq:
        d,u=heapq.heappop(pq)
        if d>dist[u]:
            continue
        for v,w in graph[u]:
            weight=w+potentials[u]-potentials[v]
            if dist[u]+weight<dist[v]:
                dist[v]=dist[u]+weight
                heapq.heappush(pq,(dist[v],v))
    return [dist[i]-potentials[source]+potentials[i] for i in range(n)]
def johnson_all_pairs_shortest_path(graph):
    n=len(graph)
    augmented_graph=[edge for edges in graph for edge in edges]
    augmented_graph.append((n,0,0))
    potentials=[float('inf')]*n
    potentials[n]=0
    for _ in range(n):
        for u,v,w in augmented_graph:
            if potentials[u]+w<potentials[v]:
                potentials[v]=potentials[u]+w
    del potentials[-1]
    all_pairs=[]
    for i in range(n):
        all_pairs.append(dijkstra(graph,i,potentials))
    return all_pairs
graph=[[[1,1],[2,2]],[[2,1]],[[3,1]]]
all_pairs=johnson_all_pairs_shortest_path(graph)
for row in all_pairs:
    print(row)
#测试111
def matrix_chain_order(dimensions):
    n=len(dimensions)-1
    dp=[[0]*n for _ in range(n)]
    split=[[0]*n for _ in range(n)]
    for length in range(2,n+1):
        for i in range(n-length+1):
            j=i+length-1
            dp[i][j]=float('inf')
            for k in range(i,j):
                cost=dp[i][k]+dp[k+1][j]+dimensions[i]*dimensions[k+1]*dimensions[j+1]
                if cost<dp[i][j]:
                    dp[i][j]=cost
                    split[i][j]=k
    return dp,split
def print_optimal_parens(split,i,j):
    if i==j:
        print(f"A{i}",end="")
    elif i+1==j:
        print("(",end="")
        print_optimal_parens(split,i,split[i][j])
        print_optimal_parens(split,split[i][j]+1,j)
        print(")",end="")
dimensions=[30,35,15,5,10,20,25]
dp,split=matrix_chain_order(dimensions)
print_optimal_parens(split,0,len(dimensions)-2)
print(dp[0][len(dimensions)-2])
#测试112
from collections import deque
def spfa(graph,source):
    n=len(graph)
    dist=[float('inf')]*n
    dist[source]=0
    in_queue=[False]*n
    queue=deque([source])
    in_queue[source]=True
    while queue:
        u=queue.popleft()
        in_queue[u]=False
        for v,w in graph[u]:
            if dist[u]+w<dist[v]:
                dist[v]=dist[u]+w
                if not in_queue[v]:
                    queue.append(v)
                    in_queue[v]=True
    return dist
graph=[[1,2],[2,3],[3,4],[4,1],[1,3]]
source=0
distances=spfa(graph,source)
print(distances)
#测试113
class HopcroftKarp:
    def __init__(self, graph):
        self.graph = graph
        self.left=set()
        self.right=set()
        self.match={}
        self.dist={}
        for u in graph:
            self.left.add(u)
            for v in graph[u]:
                self.right.add(v)
    def bfs(self):
        from collections import deque
        queue=deque()
        for u in self.left:
            if u not in self.match:
                self.dist[u]=0
                queue.append(u)
            elif u not in self.dist:
                self.dist[u]=float('inf')
        self.dist[None]=float('inf')
        while queue:
            u=queue.popleft()
            if self.dist[u]<self.dist[None]:
                for v in self.graph[u]:
                    if self.dist[self.match.get(v,None)]==float('inf'):
                        self.dist[self.match.get(v,None)]=self.dist[u]+1
                        queue.append(self.match.get(v,None))
        return self.dist[None]!=float('inf')
    def dfs(self, u):
        if u is not None:
            for v in self.graph[u]:
                if self.dist[self.match.get(v,None)]==self.dist[u]+1:
                    if self.dfs(self.match.get(v,None)):
                        self.match[v]=u
                        self.match[u]=v
                        return True
            self.dist[u]=float('inf')
            return False
        return True
    def max_matching(self):
        matching_count=0
        while self.bfs():
            for u in self.left:
                if u not in self.match:
                    if self.dfs(u):
                        matching_count+=1
        return matching_count,self.match
graph={0:[1,2],1:[2],2:[3],3:[4],4:[2]}
hk=HopcroftKarp(graph)
print(hk.max_matching())
#测试114
def rabin_karp_multi_pattern_search(text, patterns,prime=101,base=256):
    def hash_function(pattern):
        h=0
        for char in pattern:
            h=(h*base+ord(char))%prime
        return h
    def rehash(old_char,new_char,old_hash,pattern_length):
        return(old_hash-ord(old_char)*pow(base,pattern_length-1,prime)*pow(base,prime-2,prime))%prime
    n=len(text)
    m=max(len(pattern) for pattern in patterns)
    hashes=[hash_function(pattern) for pattern in patterns]
    text_hash=hash_function(text[:m])
    matches=[]
    for i in range(n-m+1):
        for j,pattern in enumerate(patterns):
            if text_hash==hashes[j] and text[i:i+m]==pattern:
                matches.append((i,pattern))
        if i<n-m:
            text_hash=rehash(text[i],text[i+m],text_hash,m)
    return matches
#测试115
def reversed_graph(graph):
    reversed_graph={}
    for u in graph:
        reversed_graph[u]=[]
        for v in graph[u]:
            if v not in reversed_graph:
                reversed_graph[v]=[]
            reversed_graph[v].append(u)
    return reversed_graph
def dfs(graph,node,visited,stack=None):
    visited[node]=True
    for neighbor in graph[node]:
        if not visited[neighbor]:
            dfs(graph,neighbor,visited,stack)
    if stack is not None:
        stack.append(node)
def kosaraju_scc(graph):
    n=len(graph)
    visited=[False]*n
    stack=[]
    for node in graph:
        if not visited[node]:
            dfs(graph,node,visited,stack)
    reverse_graph=reversed_graph(graph)
    visited=[False]*n
    scc=[]
    while stack:
        node=stack.pop()
        if not visited[node]:
            scc=[]
            dfs(reversed_graph,node,visited,scc)
            sccs.append(scc)
    return sccs


a=2
b=a+2
def f1(x):
    return x
def f2(x):
    return x*x
if a==2:
    a+=f1(b)
    f2(a)
