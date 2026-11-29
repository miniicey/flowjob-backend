"""Identical render requests are served from a small in-process cache; any change renders again."""
import asyncio

from app.cv import http


def test_identical_pdf_requests_render_once_and_changes_render_again():
    http._PDF_CACHE.clear()
    calls = []

    def renderer(name, email, content):
        calls.append(content['summary'])
        return f'%PDF {content["summary"]}'.encode()

    async def go():
        a = await http.render_pdf(renderer, 'Lina', 'l@example.test', {'summary': 'one'})
        b = await http.render_pdf(renderer, 'Lina', 'l@example.test', {'summary': 'one'})
        c = await http.render_pdf(renderer, 'Lina', 'l@example.test', {'summary': 'two'})
        d = await http.render_pdf(renderer, 'Other', 'l@example.test', {'summary': 'one'})
        return a, b, c, d

    a, b, c, d = asyncio.run(go())
    assert a == b == b'%PDF one' and c == b'%PDF two' and d == b'%PDF one'
    assert calls == ['one', 'two', 'one']  # the name is part of the key, so a different name renders again


def test_cache_is_bounded():
    http._PDF_CACHE.clear()

    async def go():
        for i in range(http._PDF_CACHE_SIZE + 10):
            await http.render_pdf(lambda n, e, c: b'x', 'n', 'e', {'i': i})

    asyncio.run(go())
    assert len(http._PDF_CACHE) == http._PDF_CACHE_SIZE
