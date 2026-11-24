#!/usr/bin/env bash
# 对拍脚本：用随机数据比较正解和暴力的输出。
#
# 用法：
#   bash duipai.sh <正解> <暴力> <数据生成器> [轮数，默认 300]
#
# 三个程序都可以是 .cpp / .java / .py：
#   - .cpp  用 g++ -std=c++17 -O2 编译
#   - .java 用 javac 编译，运行时类名取文件名（例如 Main.java → Main）
#   - .py   用 python3 运行
# 数据生成器会收到一个命令行参数：随机种子（1, 2, 3, ...），
# 它要把一组输入数据打印到标准输出。
#
# 出现不一致时停下，打印那组输入和两边的输出，退出码为 1。
# 全部一致时退出码为 0。

set -u

if [ $# -lt 3 ]; then
    sed -n '2,15p' "$0"
    exit 2
fi

SOL=$1
BRUTE=$2
GEN=$3
ROUNDS=${4:-300}

WORK=$(mktemp -d "${TMPDIR:-/tmp}/duipai.XXXXXX")
echo "工作目录：$WORK"

# 选 C++ 编译器：优先用 GNU g++（Homebrew 装的是 g++-14 这类名字）。
# macOS 自带的 g++ 其实是 clang，没有 <bits/stdc++.h>，这时生成一个替代头文件。
CXX=""
for c in g++-16 g++-15 g++-14 g++-13 g++-12 g++-11; do
    if command -v "$c" > /dev/null 2>&1; then CXX=$c; break; fi
done
CXX_EXTRA=()
if [ -z "$CXX" ]; then
    CXX=g++
    if ! echo '#include <bits/stdc++.h>' | $CXX -std=c++17 -x c++ -fsyntax-only - > /dev/null 2>&1; then
        mkdir -p "$WORK/include/bits"
        cat > "$WORK/include/bits/stdc++.h" <<'HDR'
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <cctype>
#include <climits>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <functional>
#include <iomanip>
#include <iostream>
#include <list>
#include <map>
#include <numeric>
#include <queue>
#include <random>
#include <set>
#include <sstream>
#include <stack>
#include <string>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>
HDR
        CXX_EXTRA=(-I "$WORK/include")
    fi
fi

# 编译一个程序，并把运行它的命令写进变量名为 $2 的变量
prepare() {
    local src=$1 var=$2 role=$3
    if [ ! -f "$src" ]; then
        echo "找不到文件：$src" >&2
        exit 2
    fi
    local abs
    abs=$(cd "$(dirname "$src")" && pwd)/$(basename "$src")
    case "$src" in
        *.cpp)
            if ! $CXX -std=c++17 -O2 ${CXX_EXTRA[@]+"${CXX_EXTRA[@]}"} "$abs" -o "$WORK/$role" 2> "$WORK/$role.compile.log"; then
                echo "$src 编译失败：" >&2
                cat "$WORK/$role.compile.log" >&2
                exit 2
            fi
            printf -v "$var" '%s' "$WORK/$role"
            ;;
        *.java)
            mkdir -p "$WORK/$role.classes"
            if ! javac -encoding UTF-8 -d "$WORK/$role.classes" "$abs" 2> "$WORK/$role.compile.log"; then
                echo "$src 编译失败：" >&2
                cat "$WORK/$role.compile.log" >&2
                exit 2
            fi
            local cls
            cls=$(basename "$src" .java)
            printf -v "$var" '%s' "java -Xss256m -cp $WORK/$role.classes $cls"
            ;;
        *.py)
            printf -v "$var" '%s' "python3 $abs"
            ;;
        *)
            echo "不支持的文件类型：$src（只支持 .cpp / .java / .py）" >&2
            exit 2
            ;;
    esac
}

prepare "$SOL" RUN_SOL sol
prepare "$BRUTE" RUN_BRUTE brute
prepare "$GEN" RUN_GEN gen

for ((i = 1; i <= ROUNDS; i++)); do
    if ! $RUN_GEN "$i" > "$WORK/in.txt" 2> "$WORK/gen.err"; then
        echo "第 $i 组：数据生成器运行出错" >&2
        cat "$WORK/gen.err" >&2
        exit 2
    fi
    if ! $RUN_SOL < "$WORK/in.txt" > "$WORK/sol.out" 2> "$WORK/sol.err"; then
        echo "第 $i 组：正解运行出错（可能是 RE）"
        echo "----- 输入 -----"; cat "$WORK/in.txt"
        echo "----- 错误信息 -----"; cat "$WORK/sol.err"
        exit 1
    fi
    if ! $RUN_BRUTE < "$WORK/in.txt" > "$WORK/brute.out" 2> "$WORK/brute.err"; then
        echo "第 $i 组：暴力运行出错"
        echo "----- 输入 -----"; cat "$WORK/in.txt"
        echo "----- 错误信息 -----"; cat "$WORK/brute.err"
        exit 1
    fi
    # 忽略行尾空格和末尾空行的差异，和大多数 OJ 的比较方式一致
    if ! diff -Bw "$WORK/sol.out" "$WORK/brute.out" > /dev/null; then
        echo "第 $i 组：输出不一致"
        echo "----- 输入 -----"; cat "$WORK/in.txt"
        echo "----- 正解输出 -----"; cat "$WORK/sol.out"
        echo "----- 暴力输出 -----"; cat "$WORK/brute.out"
        exit 1
    fi
    if ((i % 50 == 0)); then
        echo "已通过 $i 组"
    fi
done

echo "全部 $ROUNDS 组一致"
rm -rf "$WORK"
exit 0
