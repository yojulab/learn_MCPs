# Counting Chars MCP Server
### from [인공지능 MCP 서버 만들기 | 챗GPT 클로드](https://youtu.be/H8Dl3ljKe00?si=lHc7jLMkw3wckUec)
Node.js server implementing Model Context Protocol (MCP) for counting character occurrences in strings.

## Features

- Count occurrences of a character in a string
- Count occurrences of a substring in a string
- Case-sensitive and case-insensitive counting options

## API

```bash
mkdir -p /path/to/repository/servers/src/counting-chars
cd /path/to/repository/servers/src/counting-chars
```


- **count_occurrences**
  - Count occurrences of a character or substring in a string
  - Inputs:
    - `text` (string): The text to search in
    - `search` (string): The character or substring to count
    - `caseSensitive` (boolean): Whether to perform a case-sensitive count (default: true)

## need this
```prompt
strawberry에 r이 몇개 있는지 세어줘.
```

## Prompts

### Create similar MCP server

To create a new MCP server with a similar structure, use the following prompt:

Example:
```
filesystem 폴더 내 파일 코드 학습
```
```
새로운 MCP 서버를 만들거야. 서버의 이름은 counting-chars
역할은 주어진 문자열 안에 특정 문자나 단어가 몇번 반복되는지를 세는 역할이야.
재료는 두개가 주어져, 첫번째는 문자열, 두번째는 문자열 안에 반복될것으로 여겨지는 문자나 문자열.
응답은 이게 몇번 반복되는지에 대한 숫자.
앞서 공부한 프로젝트와 꼭닮은 모습으로 작성
```
## Build

npm build:

```bash
~$ cd /path/to/repository/servers/src/counting-chars
~$ npm i && npm run build
```

## Usage with Claude Desktop
Add this to your `claude_desktop_config.json`:

### NPX

```json
{
  "mcpServers": {
    "counting-chars": {
      "command": "node",
      "args":[
          "/path/to/repository/servers/src/counting-chars/dist/index.js"
      ]
    }
  }
}
```

## License

This MCP server is licensed under the MIT License. This means you are free to use, modify, and distribute the software, subject to the terms and conditions of the MIT License. For more details, please see the LICENSE file in the project repository. 