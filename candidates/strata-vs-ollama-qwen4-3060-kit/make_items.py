#!/usr/bin/env python3
"""Writes quality_items.json: 30 grade-school maths problems and 30 short Python tasks, all written for this test on 2026-12-27.

Each maths answer is computed here from the arithmetic beside it. Each Python task has a reference solution (not sent to any model)
that must pass its own tests: `score_quality.py selftest`."""
import json
M = [  # (problem, answer as arithmetic)
 ("A baker fills 7 trays with 12 rolls each and then sells 58 rolls. How many rolls are left?", 7*12-58),
 ("Tickets cost $9 for adults and $5 for children. A group buys 4 adult tickets and 11 child tickets. What is the total in dollars?", 4*9+11*5),
 ("A tank holds 240 litres and is one quarter full. A pump adds 15 litres a minute. How many minutes until it is full?", (240-60)/15),
 ("Nora reads 18 pages on each weekday and 35 pages on each day of the weekend. How many pages does she read in 3 full weeks?", 3*(5*18+2*35)),
 ("A rope 96 cm long is cut into 5 equal pieces, with 11 cm left over. How long is each piece in centimetres?", (96-11)/5),
 ("A jacket costs $80. It is reduced by 25%, and then a $6 voucher is taken off. What is the final price in dollars?", 80*.75-6),
 ("A farmer has 3 times as many hens as ducks. There are 64 birds in total. How many hens are there?", 64/4*3),
 ("A bus leaves with 23 people. At the first stop 9 get off and 14 get on. At the second stop half of the people on board get off. How many are left on the bus?", (23-9+14)/2),
 ("Paint covers 12 square metres per litre. A wall is 9 metres long and 4 metres high, and it needs two coats. How many litres are needed?", 9*4*2/12),
 ("Sam saves $14 a week. After 6 weeks he spends $37 and then saves for 3 more weeks at the same rate. How many dollars does he have?", 9*14-37),
 ("A box holds 24 pencils. A school orders 15 boxes and shares the pencils equally among 9 classes. How many pencils does each class get?", 15*24/9),
 ("A train travels 210 km in 3 hours. At the same speed, how many kilometres does it travel in 5 hours?", 210/3*5),
 ("Lena is 4 years older than twice her brother's age. Her brother is 13. How old will Lena be in 6 years?", 2*13+4+6),
 ("A recipe for 4 people uses 300 g of rice. How many grams are needed for 14 people?", 300/4*14),
 ("A shop buys mugs for $3 and sells them for $7. One day it sells 46 mugs and pays $52 in rent. What is its profit for the day in dollars?", 46*4-52),
 ("There are 5 shelves with 32 books each. 27 books are lent out and 8 of those come back. How many books are on the shelves?", 5*32-27+8),
 ("A rectangle has a perimeter of 54 cm and a width of 10 cm. What is its area in square centimetres?", (54/2-10)*10),
 ("A phone battery loses 6% every hour. It starts at 88%. After how many whole hours is it at 40%?", (88-40)/6),
 ("Three friends share a $126 bill. Ana pays half, and the other two split the rest equally. How many dollars does each of the other two pay?", 126/2/2),
 ("A machine makes 45 parts in 20 minutes. How many parts does it make in 3 hours?", 45*9),
 ("A garden has 8 rows of 15 plants. One fifth of the plants die, and 17 new ones are planted. How many plants are there now?", 8*15*4/5+17),
 ("Omar cycles 12 km to work and 12 km back, 4 days a week. In how many weeks does he cycle 672 km?", 672/(24*4)),
 ("A bag has 60 sweets. Kim takes one third, and then Lee takes one quarter of what is left. How many sweets remain?", 60*2/3*3/4),
 ("A film starts at 18:45 and lasts 2 hours and 35 minutes. There is a 15 minute break. How many minutes after 20:00 does it end?", (18*60+45+155+15)-20*60),
 ("A crate of 18 bottles weighs 27 kg in total. The empty crate weighs 4.5 kg. How many kilograms does each bottle weigh?", (27-4.5)/18),
 ("A class of 28 pupils has 6 more girls than boys. How many girls are there?", (28+6)/2),
 ("Water costs $2.50 per bottle, or $13 for a pack of 6. How many dollars do you save by buying 4 packs instead of 24 single bottles?", 24*2.5-4*13),
 ("A painter works 7 hours a day at $26 an hour. He also gets $40 for travel each day. How many dollars does he earn in 5 days?", 5*(7*26+40)),
 ("The average of four numbers is 21. Three of them are 17, 25 and 30. What is the fourth number?", 4*21-17-25-30),
 ("A car uses 6 litres of fuel per 100 km. Fuel costs $1.75 a litre. How many dollars does a 350 km trip cost?", 350/100*6*1.75),
]
P = [  # (function name, task, tests, reference solution)
 ("count_vowels","Return how many of the letters a, e, i, o, u appear in the string s. Count upper and lower case.",["count_vowels('Hello World')==3","count_vowels('')==0","count_vowels('AEIOUxyz')==5"],"def count_vowels(s):\n    return sum(c in 'aeiou' for c in s.lower())"),
 ("second_largest","Return the second largest distinct value in the list nums, or None if there isn't one.",["second_largest([4,9,9,2])==4","second_largest([5,5])is None","second_largest([-1,-7,-3])==-3"],"def second_largest(nums):\n    u=sorted(set(nums))\n    return u[-2] if len(u)>1 else None"),
 ("run_length","Compress the string s by replacing each run of the same character with the character followed by the run's length, for example 'aaab' gives 'a3b1'.",["run_length('aaab')=='a3b1'","run_length('')==''","run_length('abca')=='a1b1c1a1'"],"def run_length(s):\n    from itertools import groupby\n    return ''.join(k+str(len(list(g))) for k,g in groupby(s))"),
 ("is_leap","Return True if year is a leap year in the Gregorian calendar, otherwise False.",["is_leap(2000) is True","is_leap(1900) is False","is_leap(2024) is True","is_leap(2023) is False"],"def is_leap(year):\n    return year%4==0 and (year%100!=0 or year%400==0)"),
 ("flatten","Flatten a list that may contain lists nested to any depth. Keep the order.",["flatten([1,[2,[3,[]],4]])==[1,2,3,4]","flatten([])==[]","flatten([['a'],'b'])==['a','b']"],"def flatten(x):\n    r=[]\n    for i in x:\n        r+=flatten(i) if isinstance(i,list) else [i]\n    return r"),
 ("to_roman","Convert an integer n from 1 to 3999 to a Roman numeral.",["to_roman(4)=='IV'","to_roman(1994)=='MCMXCIV'","to_roman(3999)=='MMMCMXCIX'"],"def to_roman(n):\n    r=''\n    for v,s in [(1000,'M'),(900,'CM'),(500,'D'),(400,'CD'),(100,'C'),(90,'XC'),(50,'L'),(40,'XL'),(10,'X'),(9,'IX'),(5,'V'),(4,'IV'),(1,'I')]:\n        r+=s*(n//v); n%=v\n    return r"),
 ("merge_intervals","Merge overlapping or touching intervals. The input is a list of [start, end] lists. Return them sorted by start.",["merge_intervals([[1,3],[2,6],[8,10]])==[[1,6],[8,10]]","merge_intervals([[5,7],[1,5]])==[[1,7]]","merge_intervals([])==[]"],"def merge_intervals(iv):\n    r=[]\n    for a,b in sorted(iv):\n        if r and a<=r[-1][1]: r[-1][1]=max(b,r[-1][1])\n        else: r.append([a,b])\n    return r"),
 ("word_count","Return a dictionary that maps each word in the string s to how often it appears. Words are separated by spaces. Ignore case.",["word_count('a b A')=={'a':2,'b':1}","word_count('')=={}","word_count('to be  or not to be')=={'to':2,'be':2,'or':1,'not':1}"],"def word_count(s):\n    d={}\n    for w in s.lower().split(): d[w]=d.get(w,0)+1\n    return d"),
 ("is_balanced","Return True if every (, [ and { in the string s is closed by the right bracket in the right order. Ignore other characters.",["is_balanced('(a[b]{c})') is True","is_balanced('(]') is False","is_balanced('((') is False","is_balanced('') is True"],"def is_balanced(s):\n    p={')':'(',']':'[','}':'{'};k=[]\n    for c in s:\n        if c in '([{': k.append(c)\n        elif c in p:\n            if not k or k.pop()!=p[c]: return False\n    return not k"),
 ("rotate","Return the list xs rotated to the right by k places. k can be larger than the list.",["rotate([1,2,3,4],1)==[4,1,2,3]","rotate([1,2,3],4)==[3,1,2]","rotate([],3)==[]"],"def rotate(xs,k):\n    if not xs: return []\n    k%=len(xs)\n    return xs[-k:]+xs[:-k] if k else xs[:]"),
 ("primes_up_to","Return a list of all prime numbers up to and including n.",["primes_up_to(10)==[2,3,5,7]","primes_up_to(1)==[]","primes_up_to(2)==[2]"],"def primes_up_to(n):\n    return [i for i in range(2,n+1) if all(i%j for j in range(2,int(i**.5)+1))]"),
 ("transpose","Transpose a matrix given as a list of equal-length rows.",["transpose([[1,2,3],[4,5,6]])==[[1,4],[2,5],[3,6]]","transpose([[7]])==[[7]]"],"def transpose(m):\n    return [list(r) for r in zip(*m)]"),
 ("title_case","Make the first letter of each word in s upper case and the rest lower case. Keep single spaces between words.",["title_case('hELLO wORLD')=='Hello World'","title_case(\"it's fine\")==\"It's Fine\"","title_case('')==''"],"def title_case(s):\n    return ' '.join(w[:1].upper()+w[1:].lower() for w in s.split(' '))"),
 ("digit_sum","Return the sum of the decimal digits of the integer n. n can be negative.",["digit_sum(1234)==10","digit_sum(-56)==11","digit_sum(0)==0"],"def digit_sum(n):\n    return sum(map(int,str(abs(n))))"),
 ("chunk","Split the list xs into lists of length n. The last one can be shorter.",["chunk([1,2,3,4,5],2)==[[1,2],[3,4],[5]]","chunk([],3)==[]","chunk([1],5)==[[1]]"],"def chunk(xs,n):\n    return [xs[i:i+n] for i in range(0,len(xs),n)]"),
 ("common_prefix","Return the longest prefix shared by every string in the list words. Return '' for an empty list.",["common_prefix(['flower','flow','flight'])=='fl'","common_prefix(['a','b'])==''","common_prefix([])==''","common_prefix(['same'])=='same'"],"def common_prefix(words):\n    if not words: return ''\n    a,b=min(words),max(words);i=0\n    while i<len(a) and i<len(b) and a[i]==b[i]: i+=1\n    return a[:i]"),
 ("group_anagrams","Group words that are anagrams of each other. Return a list of groups. Sort the words inside each group, and sort the groups by their first word.",["group_anagrams(['tea','eat','bat'])==[['bat'],['eat','tea']]","group_anagrams([])==[]"],"def group_anagrams(words):\n    d={}\n    for w in words: d.setdefault(''.join(sorted(w)),[]).append(w)\n    return sorted(sorted(g) for g in d.values())"),
 ("caesar","Shift each letter of s forward by k places in the alphabet, wrapping round. Keep the case, and leave other characters alone.",["caesar('abc XYZ!',3)=='def ABC!'","caesar('Hi',0)=='Hi'","caesar('b',-1)=='a'"],"def caesar(s,k):\n    r=''\n    for c in s:\n        if 'a'<=c<='z': r+=chr((ord(c)-97+k)%26+97)\n        elif 'A'<=c<='Z': r+=chr((ord(c)-65+k)%26+65)\n        else: r+=c\n    return r"),
 ("binary_search","Return the index of target in the sorted list xs, or -1 if it isn't there. The values are distinct.",["binary_search([1,3,5,7],5)==2","binary_search([1,3],2)==-1","binary_search([],1)==-1"],"def binary_search(xs,target):\n    return xs.index(target) if target in xs else -1"),
 ("moving_average","Return the averages of every run of n values in a row in the list xs, in order.",["moving_average([1,2,3,4],2)==[1.5,2.5,3.5]","moving_average([5],1)==[5.0]","moving_average([1,2],3)==[]"],"def moving_average(xs,n):\n    return [sum(xs[i:i+n])/n for i in range(len(xs)-n+1)]"),
 ("parse_duration","Convert a string such as '1h30m', '45m' or '2h' to a number of minutes.",["parse_duration('1h30m')==90","parse_duration('45m')==45","parse_duration('2h')==120"],"def parse_duration(s):\n    t=0;n=''\n    for c in s:\n        if c.isdigit(): n+=c\n        else: t+=int(n)*(60 if c=='h' else 1);n=''\n    return t"),
 ("dedupe","Remove repeated values from the list xs. Keep the first of each, in the original order.",["dedupe([3,1,3,2,1])==[3,1,2]","dedupe([])==[]","dedupe(['b','b'])==['b']"],"def dedupe(xs):\n    return list(dict.fromkeys(xs))"),
 ("gcd_list","Return the greatest common divisor of a list of positive integers with at least one value.",["gcd_list([12,18,30])==6","gcd_list([7])==7","gcd_list([8,9])==1"],"def gcd_list(xs):\n    from math import gcd\n    from functools import reduce\n    return reduce(gcd,xs)"),
 ("is_palindrome","Return True if s reads the same backwards. Ignore case and anything that isn't a letter or digit.",["is_palindrome('A man, a plan, a canal: Panama') is True","is_palindrome('ab') is False","is_palindrome('') is True"],"def is_palindrome(s):\n    t=[c for c in s.lower() if c.isalnum()]\n    return t==t[::-1]"),
 ("invert_dict","Swap the keys and values of the dictionary d. Each new value is the sorted list of the old keys that had that value.",["invert_dict({'a':1,'b':2,'c':1})=={1:['a','c'],2:['b']}","invert_dict({})=={}"],"def invert_dict(d):\n    r={}\n    for k in sorted(d): r.setdefault(d[k],[]).append(k)\n    return r"),
 ("spiral","Return the values of a matrix (a list of equal-length rows) in clockwise spiral order, starting at the top left.",["spiral([[1,2,3],[4,5,6],[7,8,9]])==[1,2,3,6,9,8,7,4,5]","spiral([[1,2],[3,4]])==[1,2,4,3]","spiral([])==[]"],"def spiral(m):\n    r=[]\n    while m:\n        r+=m[0]; m=[list(x) for x in zip(*m[1:])][::-1]\n    return r"),
 ("change","Return the smallest number of coins that add up to amount, using any number of each coin in the list coins. Return -1 if it can't be done.",["change([1,5,10,25],63)==6","change([1,3,4],6)==2","change([2],3)==-1","change([5],0)==0"],"def change(coins,amount):\n    b=[0]+[10**9]*amount\n    for i in range(1,amount+1):\n        for c in coins:\n            if c<=i: b[i]=min(b[i],b[i-c]+1)\n    return b[amount] if b[amount]<10**9 else -1"),
 ("mask_card","Replace every digit of the string s with '*', except the last four digits. Keep spaces and dashes where they are.",["mask_card('1234 5678 9012 3456')=='**** **** **** 3456'","mask_card('12-3456')=='**-3456'","mask_card('99')=='99'"],"def mask_card(s):\n    n=sum(c.isdigit() for c in s);r='';i=0\n    for c in s:\n        if c.isdigit():\n            i+=1; r+=c if i>n-4 else '*'\n        else: r+=c\n    return r"),
 ("top_k","Return the k most frequent values in the list xs, most frequent first. Break ties by the smaller value first.",["top_k([1,1,2,2,3],2)==[1,2]","top_k([5,4,4],1)==[4]","top_k([],3)==[]"],"def top_k(xs,k):\n    from collections import Counter\n    c=Counter(xs)\n    return sorted(c,key=lambda v:(-c[v],v))[:k]"),
 ("compare_versions","Compare two version strings such as '1.10.0' and '1.9'. Return 1 if a is newer, -1 if b is newer and 0 if they are equal. Missing parts count as 0.",["compare_versions('1.10','1.9')==1","compare_versions('1.0','1')==0","compare_versions('2.0.1','2.1')==-1"],"def compare_versions(a,b):\n    x=[int(i) for i in a.split('.')];y=[int(i) for i in b.split('.')]\n    n=max(len(x),len(y));x+=[0]*(n-len(x));y+=[0]*(n-len(y))\n    return (x>y)-(x<y)"),
]
assert len(M) == 30 and len(P) == 30
items = []
for i, (q, a) in enumerate(M, 1):
    items.append(dict(id=f"M{i:02d}", kind="maths", prompt=q + ' End with a last line in the form "ANSWER: number", with no unit.', answer=round(float(a), 6)))
for i, (fn, task, tests, ref) in enumerate(P, 1):
    sig = ref.split("\n")[0][4:-1]
    items.append(dict(id=f"P{i:02d}", kind="python", prompt=f"Write a Python function `{sig}`. {task} Reply with one Python code block and nothing else.", function=fn, tests=tests, reference=ref))
json.dump(items, open("quality_items.json", "w"), indent=1, ensure_ascii=False)
print(len(items), "items")
