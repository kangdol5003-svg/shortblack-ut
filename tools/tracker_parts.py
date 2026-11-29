"""원본 HTML에서 UT 행동 트래커 덩어리 4개를 찾아 돌려준다.

  outer_css  : 첫 <style>…</style> (휴대폰 프레임 lbf-* + 트래커 패널 lbt-* 스타일)
  collector  : <template> 안의 'UT 행동 수집기 (앱 안쪽)' <script>…</script>
  panel      : </template> 뒤 'UT 행동 트래커 패널' <script>…</script>
  boot       : 그 다음 <script>…</script> (휴대폰 프레임/폰 모드 시작 코드)

transplant(src, dst) : dst 의 네 덩어리를 src 것으로 바꾼다. 앱 본문·데이터는 그대로.
"""
import re


def _script_around(html, marker, start=0):
    i = html.index(marker, start)
    a = html.rindex('<script>', 0, i)
    b = html.index('</script>', i) + len('</script>')
    return a, b


def parts(html):
    out = {}
    a = html.index('<style>')
    b = html.index('</style>', a) + len('</style>')
    if '.lbf-body' not in html[a:b]:
        raise ValueError('첫 <style>에 휴대폰 프레임 스타일(.lbf-body)이 없음 — 트래커 구조가 아닌 원본')
    out['outer_css'] = (a, b)
    out['collector'] = _script_around(html, 'UT 행동 수집기 (앱 안쪽)')
    pa, pb = _script_around(html, 'UT 행동 트래커 패널')
    out['panel'] = (pa, pb)
    ba = html.index('<script>', pb)
    bb = html.index('</script>', ba) + len('</script>')
    if "lbf-body" not in html[ba:bb]:
        raise ValueError('패널 뒤 시작 코드에 lbf-body가 없음')
    out['boot'] = (ba, bb)
    return out


def text(html, name):
    a, b = parts(html)[name]
    return html[a:b]


def transplant(src, dst):
    sp = parts(src)
    dp = parts(dst)
    # 뒤에서부터 바꿔야 앞 위치가 안 밀린다
    for name in sorted(dp, key=lambda n: dp[n][0], reverse=True):
        a, b = dp[name]
        sa, sb = sp[name]
        dst = dst[:a] + src[sa:sb] + dst[b:]
    return dst
