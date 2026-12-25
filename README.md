# scopecreep


[![ci](https://github.com/xuange-hu/scopecreep/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/xuange-hu/scopecreep/actions/workflows/ci.yml) [![v1](https://img.shields.io/badge/tag-v1-blue)](https://github.com/xuange-hu/scopecreep/releases/tag/v1)

**这次发布给 OAuth app 多加了一个 `repo` scope，发版说明里一个字没提——scopecreep 比较两版权限清单，找出悄悄扩大的授权面。** 零依赖 Python 3.10+；text/json 双出口共用同一份 Report；每条结论带可复核证据。

## 三步跑通

```bash
cd scopecreep
python -m pip install "scopecreep @ git+https://github.com/xuange-hu/scopecreep@v1"
python -m scopecreep --before config/before.json --after config/after.json
python -m scopecreep --before config/before.json --after config/after.json --format json
python -m scopecreep --before config/before.json --after config/after.json --fail-on critical
```

第一条命令输出：

```text
scopecreep report
  scanned   : 4
  findings  : 5
  [critical] SC001 after.json:1 admin scope added
             evidence: +repo (admin)
  [high    ] SC002 after.json:1 write scope added
             evidence: +write:repo (write)
  [medium  ] SC003 after.json:1 scope count increased
             evidence: 2 -> 4 scopes
  [low     ] SC004 after.json:1 scope undocumented
             evidence: +repo undocumented
  [low     ] SC004 after.json:1 scope undocumented
             evidence: +write:repo undocumented
```

## 规则表

| ID | 严重度 | 判据 |
|---|---|---|
| SC001 | critical | a privileged scope appeared in the new grant |
| SC002 | high | a write scope was added to a previously read-only grant |
| SC003 | medium | total number of granted scopes grew |
| SC004 | low | new scope is absent from the changelog |

## 设计要点

- Scope strings are parsed into (verb, resource) so read:repo and write:repo relate.
- A bare privileged scope like `repo` is admin, not merely a longer name.
- Changelog is advisory: an undocumented new scope is a low finding, not ignored.

## 输出契约

- 零命中必须写 note，明确「未命中 ≠ 安全」。
- 解析失败写 errors，不静默跳过。
- text/json 只消费同一个 Report，格式化阶段禁止二次筛选。
- `--fail-on` 控制 findings 退出码；`none` 对 findings 恒为 0；解析或 I/O 错误固定退出 2。

## 热点交叉

2026 供应链/凭据主线：agent 拿到的 OAuth scope 越宽，提示注入能造成的破坏越大。最小权限只能靠 diff 守护。

## 许可

MIT — xuange-hu
