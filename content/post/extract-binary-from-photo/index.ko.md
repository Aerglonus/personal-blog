+++
author = "Lonus"
title = "사진에서 바이너리 데이터 추출하기"
slug = "extracting-the-binary-data-from-a-photo"
date = "2023-03-23"
description = "picoCTF 2021의 Glory of the Garden 문제를 풀면서 사진 파일에 숨겨진 플래그를 찾은 과정을 정리했습니다."
tags = [
    "write-up",
    "ctfs",
    "linux",
    "capture-the-flag",
    "hacking",
]
categories = [
    "Hacking",
    "CTFs",
    "picoCTF",
    "Challenges",
    "Linux",
]
series = ["picoCTF-challenges"]
aliases = ["extract-data"]
image = "coding-hero.jpg"
+++

> picoCTF 2021의 Glory of the Garden 문제를 어떻게 풀었는지 정리한 글입니다.

먼저 **exiftool**로 사진의 메타데이터를 살펴봤습니다. 그중에서 다음 몇 줄이 눈에 띄었습니다.

```shell
Red Tone Reproduction Curve     : (Binary data 2060 bytes, use -b option to extract)
Green Tone Reproduction Curve   : (Binary data 2060 bytes, use -b option to extract)
Blue Tone Reproduction Curve    : (Binary data 2060 bytes, use -b option to extract)
```

사진 안에 바이너리 데이터가 들어 있다는 얘기네요. 그럼 이제 궁금한 건 하나죠.

## 이 데이터를 어떻게 꺼낼까? {#how-do-i-extract-that-data}

유튜브를 좀 뒤져 보니 몇 가지 방법이 있었습니다.

> 문제의 힌트는 헥스 에디터를 써 보라는 겁니다. 이 방법으로도 데이터를 확인할 수 있지만 플래그를 찾으려면 직접 스크롤해 가며 찾아야 합니다.

## **strings** 명령어 사용하기 {#using-strings-command}

첫 번째이자 가장 간단한 방법은 **strings**를 쓰는 겁니다. 이미지의 바이너리 데이터에서 화면에 표시할 수 있는 ASCII 문자열만 뽑아 볼 수 있습니다.

> strings는 파일 안에서 출력 가능한 문자가 연속으로 나타나는 부분을 찾아 보여 줍니다.

실행한 명령어입니다.

```shell
strings garden.jpg
```

결과는 다음과 같습니다.

```shell
....
%zR}
Tw1<Oi
yg9S
F7v]
m o5Xex#
V8L;
<]zV&
ZqKvu
7g4js'
wae:uc(>YwG
6       `A
xhS~
wM=GV
gDau%~
,~J|
u)(])F
={~5
h--@3
cZi-
M(.I
]hWP&
jc#k
=7g&
mjx/
s\]|."Ue
\qZf
--------------
Here is a flag "picoCTF{more_than_m33ts_the_3y3eBdBd2cc}"
--------------
```
<!--adsense-->

## **xxd** 명령어 사용하기 {#using-xxd-command}

두 번째 방법은 **xxd**입니다. 실행하면 플래그를 포함한 이미지 파일의 데이터가 터미널에 16진수로 쭉 출력됩니다.

`xxd`로 파일의 일부만 골라 볼 수도 있습니다. 예를 들어 {{< post-link "sync-audio-ffmpeg" "Wave64 헤더에 기록된 오디오 데이터 크기를 확인할 때" >}}는 몇 바이트만 읽으면 됩니다.

> xxd는 파일이나 표준 입력을 16진수 덤프로 만들고, 반대로 덤프를 원래의 바이너리 형식으로 되돌릴 수도 있습니다.

> uuencode(1), uudecode(1)처럼 바이너리 데이터를 이메일로 보내기 적합한 ASCII 형식으로 표현할 수 있고,
> 디코딩한 결과를 표준 출력으로 보낼 수도 있습니다. 바이너리 파일의 일부를 수정할 때도 쓸 수 있어요.

실행한 명령어입니다.

```shell
xxd garden.jpg
```

결과는 다음과 같습니다.

```shell
002304a0: a9e2 cfba bf51 5c75 a71b b6e3 7b1f 97cb  .....Q\u....{...
002304b0: 25a5 f5c5 4bda c9a9 6ecf 7ed4 fc4f e1cd  %...K...n.~..O..
002304c0: 2919 e6bb 591b 9c2a 73d2 be71 bdf8 977d  )...Y..*s..q...}
002304d0: e27d 6574 fd3d 1a08 233f bd6e 99c7 6af9  .}et.=..#?.n..j.
002304e0: e2f7 fd6f fc09 ff00 9d6f fc2b ff00 9096  ...o.....o.+....
002304f0: adff 005d ff00 a0ae 7a51 8d4f 68f5 568a  ...]....zQ.Oh.V.
00230500: d9f9 9f63 4b2b c1e5 daf2 7b59 db49 4ba3  ...cK+....{Y.IK.
00230510: f43e b881 5e30 1060 8030 47d6 bacb 58cb  .>..^0.`.0G...X.
00230520: 1046 07b5 7216 df7e 5ff7 c576 363f ebab  .F..r..~_..v6?..
00230530: b70d 18ce 3ccd 6a7e 6b8d af56 b579 39ca  ....<.j~k..V.y9.
00230540: eeef 53ae 8620 31b8 751f 9514 f7fb cff5  ..S.. 1.u.......
00230550: a2bb bdac 9687 98e4 d3b2 e87f ffd9 4865  ..............He
00230560: 7265 2069 7320 6120 666c 6167 2022 7069  re is a flag "pi
00230570: 636f 4354 467b 6d6f 7265 5f74 6861 6e5f  coCTF{more_than_
00230580: 6d33 3374 735f 7468 655f 3379 3365 4264  m33ts_the_3y3eBd
00230590: 4264 3263 637d 220a                      Bd2cc}".
```

이렇게 플래그를 찾았습니다! 그런데 여기서 끝내기엔 **strings**의 출력이 너무 길더군요. 조금 더 찾아보니 **tail**로 마지막 줄만 남기고 **cut**으로 그 안에서 플래그만 뽑을 수 있었습니다. 매번 긴 명령어를 입력하지 않도록 간단한 Bash 스크립트도 만들어 봤습니다.

## 한 걸음 더 {#extra-steps}

### 파이프라인에 **tail** 추가하기 {#passing-the-tail-command-to-the-pipeline}

`tail은 무슨 일을 할까요?`

> tail은 기본적으로 각 파일의 마지막 10줄을 표준 출력으로 보냅니다. 파일을 여러 개 지정하면 각 결과 앞에 파일 이름을 표시합니다.

       -n, --lines=[+]NUM
              기본 10줄 대신 마지막 NUM줄을 출력합니다.
              -n +NUM을 쓰면 NUM번째 줄부터 출력합니다.

플래그가 마지막 줄에 있으니 파이프라인에 아래 명령어를 추가했습니다.

```shell
tail -n 1
```

그러면 **strings**로 시작하는 전체 명령어는 이렇게 됩니다.

```shell
strings garden.jpg | tail -n 1
```

실행 결과입니다.

```shell
Here is a flag "picoCTF{more_than_m33ts_the_3y3eBdBd2cc}"
```

### 파이프라인에 **cut** 추가하기 {#passing-the-cut-command-to-the-pipeline}

`cut은 무슨 일을 할까요?`

> cut은 파일의 각 줄에서 원하는 부분만 골라냅니다.
> 각 파일에서 선택한 부분을 표준 출력으로 보냅니다. 아래는 이번에 쓸 옵션입니다.

    -d, --delimiter=DELIM   탭 대신 DELIM을 필드 구분자로 사용합니다.
    -f, --fields=LIST       목록에 지정한 필드만 출력합니다.
                            -s를 쓰지 않으면 구분자가 없는 줄도 출력합니다.

출력된 줄에는 **Here is a flag**라는 문구가 붙어 있고 플래그는 큰따옴표로 둘러싸여 있습니다. 이때 **-d**로 어디서 나눌지 정하고 **-f**로 어느 부분을 가져올지 고르면 됩니다. 먼저 **-d**만 지정해 볼게요.

```shell
-d '"'
```

이제 **cut**은 큰따옴표를 만날 때마다 문자열을 필드로 나눕니다. 그런데 **-d**로 구분자만 지정하고 **-f**로 필드를 고르지 않으면 아래와 같은 오류가 납니다.

```shel
cut: you must specify a list of bytes, characters, or fields
```

그러면 플래그가 몇 번째 필드인지부터 알아봐야겠죠. **cut**이 문자열을 나누는 방식을 살펴봅시다.

```shell
Here is the Flag  "picoCTF{more_than_m33ts_the_3y3eBdBd2cc}"
|______1________| |___________________2____________________|
```

**Here is the Flag "picoCTF{more_than_m33ts_the_3y3eBdBd2cc}"** 안에는 구분자인 큰따옴표가 두 번 나옵니다. 그래서 **cut**은 이 줄을 세 필드로 나눕니다.

```
1. `Here is the flag`
2. "picoCTF{more_than_m33ts_the_3y3eBdBd2cc}"
3. empty field
```

이제 **-f**로 남길 필드를 고르면 됩니다. 플래그가 두 번째 필드에 있으니 **-f 2**를 사용합니다.

여기서 `-d '"'`의 역할은 큰따옴표를 필드 구분자로 지정하는 겁니다. 두 번째 필드만 꺼내면 양쪽 큰따옴표는 자연스럽게 빠집니다.

최종 명령어입니다.

```bash
strings garden.jpg | tail -n 1 | cut -d '"' -f2
```

실행 결과입니다.

```bash
picoCTF{more_than_m33ts_the_3y3eBdBd2cc}
```

매번 이 긴 명령어를 입력하기 귀찮아서 Bash 파일에 넣었습니다. 이제 스크립트를 실행할 때 사진 이름만 넘겨주면 됩니다.
**.sh** 파일을 만들고 명령어에서 사진 이름이 들어갈 자리를 위치 매개변수로 바꾸면 아래처럼 실행할 수 있습니다.

```bash
./<filename>.sh garden.jpg
```

수정한 스크립트는 이렇게 생겼습니다.

```bash
#!/bin/bash
strings "$1" | tail -n 1 | cut -d '"' -f2
```

여기서 **$1**은 스크립트를 실행할 때 넘긴 첫 번째 인수입니다. 예를 들어 **./bashfile.sh garden.jpg**를 실행하면 **$1** 자리에 **garden.jpg**가 들어갑니다. 다른 사진을 검사할 때도 스크립트를 고칠 필요 없이 파일 이름만 바꾸면 됩니다.
