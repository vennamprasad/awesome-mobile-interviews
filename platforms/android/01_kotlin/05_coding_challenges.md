# 💻 Kotlin Coding Challenges

> **Targeted for Interview Practice**
> **Note:** Common algorithmic problems solved in idiomatic Kotlin with complexity analysis, edge cases, test cases, and interview follow-ups.

![Kotlin](https://img.shields.io/badge/Language-Kotlin-7F52FF?style=for-the-badge&logo=kotlin&logoColor=white)
![Algorithms](https://img.shields.io/badge/Focus-Algorithms-orange?style=for-the-badge)

---

## 📖 Table of Contents
- [1. Prime Number Check](#1-prime-number-check)
- [2. Two Sum](#2-two-sum)
- [3. Reverse a String (Without Built-In Reverse)](#3-reverse-a-string-without-built-in-reverse)
- [4. Valid Palindrome (Two Pointers)](#4-valid-palindrome-two-pointers)
- [5. Factorial (Iterative & Tail Recursion)](#5-factorial-iterative--tail-recursion)

---

### 1. Prime Number Check

#### Problem Statement
Given an integer `n`, determine whether `n` is a prime number (an integer greater than `1` whose only positive divisors are `1` and itself).

#### Input and Output
- **Input:** `n: Int` (e.g., `29`, `1`, `-7`, `4`)
- **Output:** `Boolean` (`true` if prime, `false` otherwise)

#### Constraints
- `Int.MIN_VALUE <= n <= Int.MAX_VALUE`
- Handle `n <= 1` and `n == Int.MAX_VALUE` without integer overflow in loop bounds.

#### Brute-Force Approach
Check every integer `i` from `2` to `n - 1` for divisibility (`n % i == 0`).
- **Time Complexity:** $O(n)$
- **Space Complexity:** $O(1)$

#### Optimized Approach
Divisors occur in pairs `(a, b)` where `a * b == n`, so at least one factor is $\le \sqrt{n}$. Checking `2`, `3`, and candidates of the form $6k \pm 1$ up to $\sqrt{n}$ (written safely as `i <= n / i` to avoid `Int` multiplication overflow) cuts checks by ~3x compared to testing every odd integer.

#### Kotlin Implementation
```kotlin
fun isPrime(n: Int): Boolean {
    if (n <= 1) return false
    if (n <= 3) return true
    if (n % 2 == 0 || n % 3 == 0) return false

    var i = 5
    while (i <= n / i) {
        if (n % i == 0 || n % (i + 2) == 0) return false
        i += 6
    }
    return true
}
```

#### Complexity Analysis
- **Time Complexity:** $O(\sqrt{n})$
- **Space Complexity:** $O(1)$

#### Edge Cases
- `n <= 1` (`0`, `1`, negative numbers) -> `false`
- Smallest primes `2` and `3` -> `true`
- Perfect squares of primes (e.g., `9`, `25`, `49`) -> `false`
- `Int.MAX_VALUE` (`2_147_483_647`, a Mersenne prime) -> `true` without overflow because `i <= n / i` avoids `i * i` overflow

#### Test Cases
```kotlin
fun testIsPrime() {
    check(!isPrime(-5))
    check(!isPrime(0))
    check(!isPrime(1))
    check(isPrime(2))
    check(isPrime(3))
    check(!isPrime(4))
    check(!isPrime(25))
    check(isPrime(29))
    check(isPrime(Int.MAX_VALUE))
}
```

#### Interview Follow-Up Questions
1. How would you find **all** primes up to $N$ efficiently? *(Sieve of Eratosthenes in $O(N \log \log N)$ time and $O(N)$ space, or segmented sieve for very large ranges.)*
2. Why use `i <= n / i` instead of `i * i <= n` or `sqrt(n.toDouble())`? *(Avoids signed 32-bit `Int` overflow near `Int.MAX_VALUE` and avoids floating-point conversion inaccuracies.)*

---

### 2. Two Sum

#### Problem Statement
Given an integer array `nums` and an integer `target`, return the **indices** of the two distinct elements that add up to `target`. (Also commonly asked as a boolean variant: return `true` if any pair sums to `target`.)

#### Input and Output
- **Input:** `nums: IntArray`, `target: Int` (e.g., `intArrayOf(2, 7, 11, 15)`, `target = 9`)
- **Output:** `IntArray` of size `2` (e.g., `intArrayOf(0, 1)`), or empty `intArrayOf()` if no solution exists.

#### Constraints
- `0 <= nums.size <= 10^5`
- Values can be negative, zero, or duplicated (e.g., `[3, 3]`, `target = 6`).
- Cannot use the same element index twice.

#### Brute-Force Approach
Check every pair `(i, j)` with `0 <= i < j < nums.size` and verify `nums[i].toLong() + nums[j].toLong() == target.toLong()`.
- **Time Complexity:** $O(n^2)$
- **Space Complexity:** $O(1)$

#### Optimized Approach
Make a single pass with a `HashMap<Long, Int>` mapping each seen value to its index. For each index `i`, compute `complement = target.toLong() - nums[i].toLong()` (using `Long` prevents `Int` overflow on extreme inputs). If `complement` is already in the map, return `intArrayOf(seenIndex, i)`.

#### Kotlin Implementation
```kotlin
fun twoSum(nums: IntArray, target: Int): IntArray {
    val indexByValue = HashMap<Long, Int>(nums.size)
    for (i in nums.indices) {
        val current = nums[i].toLong()
        val complement = target.toLong() - current
        val matchIndex = indexByValue[complement]
        if (matchIndex != null) {
            return intArrayOf(matchIndex, i)
        }
        indexByValue[current] = i
    }
    return intArrayOf()
}
```

#### Complexity Analysis
- **Time Complexity:** $O(n)$ average ($O(n^2)$ worst-case on adversarial hash collisions).
- **Space Complexity:** $O(n)$ for the `HashMap`.

#### Edge Cases
- Empty array or single-element array -> `intArrayOf()`
- Duplicate numbers forming the target (`nums = [3, 3], target = 6`) -> returns `[0, 1]` without matching an index with itself
- Negative numbers (`nums = [-3, 4, 3, 90], target = 0`) -> `[0, 2]`
- Extreme values (`Int.MIN_VALUE`, `Int.MAX_VALUE`) -> handled safely via `Long` arithmetic

#### Test Cases
```kotlin
fun testTwoSum() {
    check(twoSum(intArrayOf(2, 7, 11, 15), 9).contentEquals(intArrayOf(0, 1)))
    check(twoSum(intArrayOf(3, 3), 6).contentEquals(intArrayOf(0, 1)))
    check(twoSum(intArrayOf(-3, 4, 3, 90), 0).contentEquals(intArrayOf(0, 2)))
    check(twoSum(intArrayOf(1), 2).isEmpty())
    check(twoSum(intArrayOf(1, 2, 3), 10).isEmpty())
}
```

#### Interview Follow-Up Questions
1. What if the input array is **already sorted** and you must use $O(1)$ extra space? *(Use two pointers `left = 0`, `right = nums.lastIndex` in $O(n)$ time and $O(1)$ space.)*
2. What if the array contains multiple pairs and you need **all unique value pairs**? *(Sort + two pointers with duplicate skipping, or track used pairs in a `Set`.)*

---

### 3. Reverse a String (Without Built-In Reverse)

#### Problem Statement
Given a `String` `str`, return a new `String` with its characters in reverse order without calling `String.reversed()` or `StringBuilder.reverse()`.

#### Input and Output
- **Input:** `str: String` (e.g., `"Hello, World!"`)
- **Output:** `String` (e.g., `"!dlroW ,olleH"`)

#### Constraints
- `0 <= str.length <= 10^5`
- Avoid $O(n^2)$ string concatenation (`reversed += str[i]`) inside a loop, because `String` is immutable on the JVM and creates a new string copy on every iteration.

#### Brute-Force Approach
Iterate backwards from `str.lastIndex` down to `0` and concatenate `result += str[i]`.
- **Time Complexity:** $O(n^2)$ due to repeated character-array copying.
- **Space Complexity:** $O(n^2)$ transient allocations ($O(n)$ final output).

#### Optimized Approach
Allocate a `CharArray(str.length)` once, swap characters with two pointers from both ends toward the center (or fill from `0..lastIndex` in reverse), and construct the final `String` in one pass.

#### Kotlin Implementation
```kotlin
fun reverseString(str: String): String {
    if (str.length <= 1) return str
    val chars = str.toCharArray()
    var left = 0
    var right = chars.lastIndex
    while (left < right) {
        val temp = chars[left]
        chars[left] = chars[right]
        chars[right] = temp
        left++
        right--
    }
    return String(chars)
}
```

#### Complexity Analysis
- **Time Complexity:** $O(n)$
- **Space Complexity:** $O(n)$ for the output `CharArray` / `String`.

#### Edge Cases
- Empty string `""` -> `""`
- Single character `"a"` -> `"a"`
- Palindrome `"level"` -> `"level"`
- Unicode / Emoji (UTF-16 surrogate pairs): reversing raw `Char` values splits surrogate pairs. If grapheme/code-point preservation is required, iterate by Unicode code points (`str.codePointCount` / `Character.toChars`).

#### Test Cases
```kotlin
fun testReverseString() {
    check(reverseString("") == "")
    check(reverseString("a") == "a")
    check(reverseString("ab") == "ba")
    check(reverseString("Hello, World!") == "!dlroW ,olleH")
}
```

#### Interview Follow-Up Questions
1. Why is `reversed += str[i]` inside a loop unacceptable in production Android code? *(Allocates $O(n^2)$ transient `String` objects, causing GC pressure and potential frame drops on large inputs.)*
2. How would you reverse words in a sentence in-place on a `CharArray` (e.g., `"the sky is blue"` -> `"blue is sky the"`)? *(Reverse the whole array, then reverse each word boundary.)*

---

### 4. Valid Palindrome (Two Pointers)

#### Problem Statement
Given a string `str`, determine whether it is a palindrome after considering only alphanumeric characters and ignoring ASCII letter case, without allocating a filtered copy with regex/string builders.

#### Input and Output
- **Input:** `str: String` (e.g., `"A man, a plan, a canal: Panama"`)
- **Output:** `Boolean` (`true` if palindrome, `false` otherwise)

#### Constraints
- `0 <= str.length <= 2 * 10^5`
- Achieve $O(1)$ auxiliary space.

#### Brute-Force Approach
Strip non-alphanumeric characters with `Regex("[^A-Za-z0-9]")`, convert to `.lowercase()`, and compare against `.reversed()`.
- **Time Complexity:** $O(n)$
- **Space Complexity:** $O(n)$ extra memory for regex output and lowercased string.

#### Optimized Approach
Use two pointers (`left` at `0`, `right` at `str.lastIndex`). Skip any non-alphanumeric characters (`!c.isLetterOrDigit()`), compare `str[left].lowercaseChar()` and `str[right].lowercaseChar()`, and move both pointers inward until `left >= right`.

#### Kotlin Implementation
```kotlin
fun isPalindrome(str: String): Boolean {
    var left = 0
    var right = str.lastIndex
    while (left < right) {
        while (left < right && !str[left].isLetterOrDigit()) left++
        while (left < right && !str[right].isLetterOrDigit()) right--

        if (str[left].lowercaseChar() != str[right].lowercaseChar()) {
            return false
        }
        left++
        right--
    }
    return true
}
```

#### Complexity Analysis
- **Time Complexity:** $O(n)$ — each character is visited at most once.
- **Space Complexity:** $O(1)$ — constant pointer state, zero heap allocations.

#### Edge Cases
- Empty string `""` or punctuation-only `"!!!"` -> `true`
- Mixed case and punctuation `"A man, a plan, a canal: Panama"` -> `true`
- Digits included `"0P"` -> `false` (digits are alphanumeric!)
- Single character `"a"` -> `true`

#### Test Cases
```kotlin
fun testIsPalindrome() {
    check(isPalindrome(""))
    check(isPalindrome("!!!"))
    check(isPalindrome("amma"))
    check(isPalindrome("A man, a plan, a canal: Panama"))
    check(!isPalindrome("0P"))
    check(!isPalindrome("race a car"))
}
```

#### Interview Follow-Up Questions
1. What if you are allowed to delete **at most one** character to form a palindrome? *(When `s[left] != s[right]`, check `isPalindromeRange(left + 1, right) || isPalindromeRange(left, right - 1)`.)*
2. Why prefer `isLetterOrDigit()` + two pointers over `Regex` in mobile code? *(Zero regex compilation/matching overhead and zero intermediate `String` allocations.)*

---

### 5. Factorial (Iterative & Tail Recursion)

#### Problem Statement
Compute the factorial $n! = n \times (n - 1) \times \dots \times 1$ for a non-negative integer `n`, where $0! = 1$.

#### Input and Output
- **Input:** `n: Int` (e.g., `5`)
- **Output:** `Long` (e.g., `120L`), throwing `IllegalArgumentException` if `n < 0` or if the result overflows `Long`.

#### Constraints
- `0 <= n <= 20` for signed 64-bit `Long` (`20! = 2,432,902,008,176,640,000`; `21!` overflows `Long.MAX_VALUE`).
- Negative inputs (`n < 0`) are undefined for standard integer factorial and must fail fast rather than silently returning `1`.

#### Naive Recursive Approach
`if (n <= 1) 1L else n * factorial(n - 1)`
- **Time Complexity:** $O(n)$
- **Space Complexity:** $O(n)$ call stack frames (risks `StackOverflowError` for large $n$ if generalized).

#### Optimized Approach
Use either an iterative loop or Kotlin `tailrec` with an accumulator so the Kotlin compiler compiles the recursion into a loop ($O(1)$ stack space).

#### Kotlin Implementation
```kotlin
tailrec fun factorialTailRec(n: Int, accumulator: Long = 1L): Long {
    require(n >= 0) { "Factorial is undefined for negative integers: $n" }
    require(n <= 20) { "Factorial of $n overflows 64-bit Long" }
    return if (n <= 1) accumulator
    else factorialTailRec(n - 1, n * accumulator)
}

fun factorialIterative(n: Int): Long {
    require(n >= 0) { "Factorial is undefined for negative integers: $n" }
    require(n <= 20) { "Factorial of $n overflows 64-bit Long" }
    var result = 1L
    for (i in 2..n) {
        result *= i
    }
    return result
}
```

#### Complexity Analysis
- **Time Complexity:** $O(n)$
- **Space Complexity:** $O(1)$ (Kotlin `tailrec` optimizes the tail call into a JVM loop with no extra stack frames).

#### Edge Cases
- `n == 0` and `n == 1` -> `1L`
- `n == 20` -> `2_432_902_008_176_640_000L` (largest exact `Long` factorial)
- `n < 0` or `n > 20` -> throws `IllegalArgumentException` via `require(...)`

#### Test Cases
```kotlin
fun testFactorial() {
    check(factorialTailRec(0) == 1L)
    check(factorialTailRec(1) == 1L)
    check(factorialTailRec(5) == 120L)
    check(factorialTailRec(20) == 2_432_902_008_176_640_000L)
    check(factorialIterative(5) == 120L)
}
```

#### Interview Follow-Up Questions
1. What conditions must a function satisfy for Kotlin's `tailrec` modifier to compile without warnings? *(The recursive call must be the very last operation in the branch—no post-call multiplication like `n * factorial(n - 1)`—and cannot be inside `try`/`catch`/`finally`.)*
2. How would you compute `100!` without overflow? *(Use `java.math.BigInteger` in an iterative loop or `fold`.)*
