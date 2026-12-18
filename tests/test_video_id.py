import pytest

from resumidor.video_id import extract_video_id

ID = "dQw4w9WgXcQ"


@pytest.mark.parametrize(
    "url",
    [
        f"https://www.youtube.com/watch?v={ID}",
        f"https://youtube.com/watch?v={ID}&t=42s",
        f"https://www.youtube.com/watch?list=PL123&v={ID}",
        f"https://m.youtube.com/watch?v={ID}",
        f"https://music.youtube.com/watch?v={ID}",
        f"https://youtu.be/{ID}",
        f"https://youtu.be/{ID}?si=abc",
        f"https://www.youtube.com/shorts/{ID}",
        f"https://www.youtube.com/embed/{ID}",
        f"https://www.youtube.com/live/{ID}",
        f"  https://youtu.be/{ID}  ",
        f"www.youtube.com/watch?v={ID}",
    ],
)
def test_extrai_id_de_urls_validas(url):
    assert extract_video_id(url) == ID


@pytest.mark.parametrize(
    "url",
    [
        "",
        "   ",
        "texto qualquer colado",
        "https://www.youtube.com/",
        "https://www.youtube.com/watch?v=curto",
        f"https://www.youtube.com/watch?v={ID}extra",
        f"https://evil.com/watch?v={ID}",
        f"https://youtube.com.evil.com/watch?v={ID}",
        f"https://evil.com/?u=youtube.com&v={ID}",
        f"ftp://youtu.be/{ID}",
        f"javascript:alert(1)//youtu.be/{ID}",
    ],
)
def test_rejeita_urls_invalidas_ou_de_outro_site(url):
    with pytest.raises(ValueError):
        extract_video_id(url)
