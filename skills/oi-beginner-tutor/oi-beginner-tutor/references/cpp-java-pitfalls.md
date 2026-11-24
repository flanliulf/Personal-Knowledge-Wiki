# C++ 与 Java 对照（C++ and Java Comparison）

学生会把两种语言的片段对着看，所以对照写法要统一。下面是写片段时直接可用的对照，以及两种语言各自的坑。

## 读入框架（Input Skeleton）

**C++**
```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    ios::sync_with_stdio(false);   // 关闭同步，读入更快
    cin.tie(nullptr);
    int n;
    cin >> n;
    return 0;
}
```
⚠️ 关闭同步后不要混用 `cin` 和 `scanf`/`printf`。

**Java**（竞赛中不要用 `Scanner` 读大数据，太慢）
```java
import java.io.*;
import java.util.*;

public class Main {                       // 洛谷要求类名为 Main
    static BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
    static StringTokenizer st;

    static String next() throws IOException {   // 按单词读，相当于 cin >> s
        while (st == null || !st.hasMoreTokens())
            st = new StringTokenizer(br.readLine());
        return st.nextToken();
    }
    static int nextInt() throws IOException { return Integer.parseInt(next()); }

    public static void main(String[] args) throws IOException {
        int n = nextInt();
        StringBuilder out = new StringBuilder();  // 输出先攒起来，最后一次性打印
        System.out.print(out);
    }
}
```

## 常用对照表（Common Equivalents）

| 功能 | C++ | Java |
|---|---|---|
| 64 位整数 | `long long` | `long` |
| 字符串相等 | `s == "abc"` | `s.equals("abc")` ⚠️ |
| 取子串 | `s.substr(起点, 长度)` | `s.substring(起点, 终点)` ⚠️ 参数含义不同 |
| 查找子串 | `s.find("ab")`，找不到为 `string::npos` | `s.indexOf("ab")`，找不到为 `-1` |
| 字符串转整数 | `stoi(s)` / `stoll(s)` | `Integer.parseInt(s)` / `Long.parseLong(s)` |
| 取第 i 个字符 | `s[i]` | `s.charAt(i)` |
| 栈 | `stack<T>`：`push` `pop` `top` `empty` | `ArrayDeque<T>`：`push` `pop` `peek` `isEmpty` |
| 队列 | `queue<T>`：`push` `pop` `front` | `ArrayDeque<T>`：`offer` `poll` `peek` |
| 优先队列 | `priority_queue<T>`（默认大根堆） | `PriorityQueue<T>`（默认小根堆）⚠️ |
| 动态数组 | `vector<int>` | `ArrayList<Integer>` |
| 映射 | `map` / `unordered_map` | `TreeMap` / `HashMap` |
| 排序 | `sort(a, a + n)` | `Arrays.sort(a, 0, n)` |
| 最大值 | `max(a, b)` | `Math.max(a, b)` |
| 结构体 | `struct Node { int x; };` | `static class Node { int x; }` |
| 全局数组清零 | `memset(a, 0, sizeof a)` | `Arrays.fill(a, 0)` |

## Java 特有的坑（Java Pitfalls）

- **`==` 比较对象**：`String`、`Integer`（超过 -128~127 时）用 `==` 比较的是地址，必须用 `equals`。
- **`Scanner` 太慢**：10⁵ 以上的输入用 `BufferedReader`。
- **`System.out.println` 太慢**：大量输出用 `StringBuilder` 或 `PrintWriter`，最后统一输出。
- **递归太深**：默认栈很小，深 DFS 会 `StackOverflowError`。解决办法：
  ```java
  new Thread(null, () -> { /* 原 main 的内容 */ }, "main", 1 << 27).start();
  ```
- **`int` 乘法溢出**：`(long) a * b`，不能写 `(long)(a * b)`。
- **`Arrays.sort(int[])` 可能被卡**：基本类型数组用的是快排，有特殊数据能卡到 O(n²)。稳妥做法是先打乱，或者用 `Integer[]` / `long[]` 转成对象排序。
- **局部变量在 lambda 里不能修改**：需要时改成数组或成员变量。
- **没有引用传参**：C++ 里 `int& pos` 的写法，Java 要改成成员变量或返回值。

## C++ 特有的坑（C++ Pitfalls）

- **局部数组不初始化**：值是随机的。全局数组才默认为 0。大数组开在全局，不要开在 `main` 里（栈空间小）。
- **`cin >> n` 后 `getline`**：会读到空行，中间加 `cin.ignore()`。
- **`int` 乘法溢出**：`1LL * a * b`。
- **`size()` 是无符号的**：`v.size() - 1` 在空容器时会变成一个很大的数。写成 `(int)v.size() - 1`。
- **`endl` 慢**：大量输出用 `'\n'`。
- **万能头 `bits/stdc++.h`** 在 macOS 自带的 clang 下可能找不到，需要用 Homebrew 的 g++，或者自行写需要的头文件。

## 对照片段约定（Snippet Conventions）

- 两份片段变量名一致，Java 里的静态方法名和 C++ 的函数名一致。
- C++ 的 `struct` 对应 Java 的 `static class`，带一个构造函数。
- C++ 用 `continue` 的地方 Java 也用 `continue`，保持控制流一致，方便对照。
- 只在 Java 有额外坑时，在 Java 片段的注释里加 `⚠️` 说明。
