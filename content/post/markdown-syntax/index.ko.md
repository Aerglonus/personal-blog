+++
author = "Hugo Authors"
title = "마크다운 문법 가이드"
date = "2022-03-11"
description = "Hugo에서 기본 마크다운 문법을 사용하고 HTML 요소에 적용된 테마 스타일을 확인하는 예제입니다."
tags = [
    "markdown",
    "css",
    "html",
    "themes",
]
categories = [
    "themes",
    "Test",
    "syntax",
]
series = ["Themes Guide"]
aliases = ["migrate-from-jekyl"]
image = "pawel-czerwinski-8uZPynIu-rQ-unsplash.jpg"
+++

<!--adsense-->

이 글에서는 Hugo 콘텐츠 파일에 쓸 수 있는 기본 마크다운 문법을 예제로 살펴봅니다. 각 HTML 요소에 Hugo 테마의 CSS가 어떻게 적용되는지도 확인할 수 있습니다.
<!--more-->

## 제목

HTML의 `<h1>`부터 `<h6>`까지는 여섯 단계의 제목을 나타냅니다. `<h1>`이 가장 높은 단계이고 `<h6>`이 가장 낮은 단계입니다.

# H1
## H2
### H3
#### H4
##### H5
###### H6

## 문단

문단이 길어지면 글을 읽는 화면의 너비에 따라 줄이 바뀝니다. 같은 문장이라도 넓은 모니터에서 읽을 때와 휴대전화에서 읽을 때 줄이 끝나는 위치가 달라집니다. 이 문단은 한글이 여러 줄에 걸쳐 표시될 때 글자 크기와 줄 간격을 살펴보기 위한 예시입니다. 브라우저 창을 조금씩 줄이면서 한 줄에 몇 글자가 들어가는지, 긴 단어가 어디에서 다음 줄로 넘어가는지 확인해 보세요.

문단 사이에 빈 줄을 넣으면 이렇게 새 문단이 시작됩니다. 앞 문단과의 간격도 확인해 보세요.

## 인용문

다른 출처에서 가져온 내용을 인용문으로 표시할 수 있습니다. 출처를 명시할 때는 `footer` 또는 `cite` 요소 안에 넣습니다. 인용문 안에는 주석이나 약어도 넣을 수 있습니다.

#### 출처를 표시하지 않은 인용문

> 이 문장은 인용문이 어떻게 표시되는지 보여 주는 예시입니다.
> 인용문 안에서도 *마크다운 문법*을 쓸 수 있다는 점을 **기억하세요**.

#### 출처를 표시한 인용문

> 메모리를 공유해서 소통하지 말고, 소통을 통해 메모리를 공유하라.\
> — *롭 파이크*[^1]

[^1]: 2015년 11월 18일 Gopherfest에서 롭 파이크가 진행한 [발표](https://www.youtube.com/watch?v=PAAkCSZUG1c)에서 인용했습니다.

## 표

표는 마크다운의 기본 명세에 포함돼 있지 않지만 Hugo에서는 별도 설정 없이 사용할 수 있습니다.

   이름 | 나이
--------|------
    밥 | 27
  앨리스 | 23

#### 표 안에서 인라인 마크다운 사용하기

| 기울임꼴 | 굵은 글씨 | 코드 |
| --------  | -------- | ------ |
| *기울임꼴* | **굵은 글씨** | `code` |

| A                                                        | B                                                                                                             | C                                                                                                                                    | D                                                 | E                                                          | F                                                                    |
|----------------------------------------------------------|---------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------|------------------------------------------------------------|----------------------------------------------------------------------|
| 첫 번째 열에 들어갈 예시 문장입니다. | 두 번째 열에는 문장을 조금 더 길게 써서 줄이 어디에서 바뀌는지 확인합니다. | 세 번째 열에는 두 문장을 넣었습니다. 열마다 글의 길이가 다르면 표의 너비가 어떻게 달라질까요? | 짧은 문장이 들어가는 열입니다. | 화면을 좁혀 표가 어떻게 표시되는지 확인해 보세요. | 마지막 열에도 예시 문장을 넣었습니다. |

## 코드 블록

#### 백틱으로 감싼 코드 블록

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Example HTML5 Document</title>
</head>
<body>
  <p>Test</p>
</body>
</html>
```

#### 공백 네 칸으로 들여쓴 코드 블록

    <!doctype html>
    <html lang="en">
    <head>
      <meta charset="utf-8">
      <title>Example HTML5 Document</title>
    </head>
    <body>
      <p>Test</p>
    </body>
    </html>

#### Hugo 내장 highlight 쇼트코드를 사용한 코드 블록
{{< highlight html >}}
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Example HTML5 Document</title>
</head>
<body>
  <p>Test</p>
</body>
</html>
{{< /highlight >}}

#### 변경 사항을 표시하는 diff 코드 블록

```diff
[dependencies.bevy]
git = "https://github.com/bevyengine/bevy"
rev = "11f52b8c72fc3a568e8bb4a4cd1f3eb025ac2e13"
- features = ["dynamic"]
+ features = ["jpeg", "dynamic"]
```

## 목록의 종류

#### 순서가 있는 목록

1. 첫 번째 항목
2. 두 번째 항목
3. 세 번째 항목

#### 순서가 없는 목록

* 목록 항목
* 다른 항목
* 또 다른 항목

#### 중첩 목록

* 과일
  * 사과
  * 오렌지
  * 바나나
* 유제품
  * 우유
  * 치즈

## 그 밖의 요소 — abbr, sub, sup, kbd, mark

{{< inline-example abbr GIF "Graphics Interchange Format" >}}는 비트맵 이미지 형식입니다.

H{{< inline-example sub 2 >}}O

X{{< inline-example sup n >}} + Y{{< inline-example sup n >}} = Z{{< inline-example sup n >}}

세션을 종료하려면 {{< inline-example kbd Ctrl >}}+{{< inline-example kbd Alt >}}+{{< inline-example kbd Delete >}}를 누르세요.

대부분의 {{< inline-example mark 도롱뇽 >}}은 야행성이며 곤충이나 지렁이 같은 작은 생물을 사냥합니다.

## 링크가 걸린 이미지

[![Google](https://www.google.com/images/branding/googlelogo/1x/googlelogo_light_color_272x92dp.png)](https://google.com)
