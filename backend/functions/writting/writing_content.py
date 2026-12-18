import re
from pathlib import Path


WRITING_README = Path(__file__).with_name("README.md")

STRUCTURE_GROUPS = (
    "Mielipiteen ilmaiseminen",
    "Perusteleminen",
    "Tekstin jäsentäminen",
    "Hyödyt ja haitat",
    "Esimerkit ja kokemukset",
    "Pyytäminen ja kysyminen",
    "Valittaminen",
    "Ehdottaminen ja suunnitteleminen",
    "Pahoittelu ja selittäminen",
    "Lopettaminen ja yhteenveto",
)

STRUCTURE_SENTENCES = (
    "Minun mielestäni suomen kielen opiskelu on tärkeää.",
    "Olen sitä mieltä, että kaikkien pitäisi liikkua säännöllisesti.",
    "Mielestäni olisi hyvä, jos koulupäivä alkaisi hieman myöhemmin.",
    "Uskon, että harjoittelu auttaa oppimaan suomea.",
    "Ajattelen, että jokainen voi auttaa ympäristöä pienillä teoilla.",
    "Minusta tuntuu, että tämä kurssi sopii minulle hyvin.",
    "Olen samaa mieltä siitä, että lasten lukeminen on tärkeää.",
    "Olen eri mieltä siitä, että auto on aina paras kulkuväline.",
    "Mielestäni tärkeintä on löytää aikaa levolle.",
    "Henkilökohtaisesti pidän enemmän junasta kuin bussista.",
    "Opiskelen suomea, koska asun Suomessa.",
    "Käytän bussia, sillä se on edullinen.",
    "Olen iloinen sen takia, että sain uuden työpaikan.",
    "Opiskelen suomea siksi, että haluan pärjätä arjessa.",
    "Juna myöhästyi. Tämän vuoksi tulin töihin myöhässä.",
    "Tie oli liukas. Tästä syystä ajoin tavallista hitaammin.",
    "Bussi kulkee usein. Siksi käytän sitä työmatkoilla.",
    "Yksi syy on se, että julkinen liikenne säästää rahaa.",
    "Tärkein syy on se, että haluan viettää enemmän aikaa perheeni kanssa.",
    "Tämä johtuu siitä, että talvella on vähän päivänvaloa.",
    "Ensinnäkin liikunta parantaa terveyttä.",
    "Toiseksi julkinen liikenne vähentää ruuhkia.",
    "Kolmanneksi yhdessä opiskelu motivoi minua.",
    "Lisäksi kirjasto tarjoaa rauhallisen paikan opiskeluun.",
    "Myös lapset voivat osallistua ympäristönsuojeluun.",
    "Samoin vanhemmat voivat näyttää hyvää esimerkkiä.",
    "Toisaalta etätyö voi tuntua yksinäiseltä.",
    "Kuitenkin säännöllinen harjoittelu auttaa oppimaan.",
    "Sen sijaan voisin kulkea töihin pyörällä.",
    "Lopuksi haluan sanoa, että pienillä teoilla on merkitystä.",
    "Yksi hyvä puoli on se, että etätyö säästää aikaa.",
    "Yksi huono puoli on se, että kotona voi olla vaikea keskittyä.",
    "Roskien lajittelusta on paljon hyötyä ympäristölle. Tästä on paljon hyötyä.",
    "Liiallisesta ruutuajasta voi olla haittaa lapsen unelle. Tästä voi olla haittaa.",
    "Kävely rauhoittaa mieltä. Se auttaa rentoutumaan työpäivän jälkeen.",
    "Verkkokurssi tarjoaa joustavuutta. Se helpottaa opiskelun sovittamista arkeen.",
    "Työ ja perhe vaativat paljon aikaa. Se vaikeuttaa arjen suunnittelua.",
    "Kortin käyttäminen tekee matkustamisesta helppoa. Se säästää aikaa ja rahaa.",
    "Unen puute heikentää keskittymistä. Se voi aiheuttaa ongelmia.",
    "Kotona ruoanlaitossa on monta puolta. Siinä on sekä hyviä että huonoja puolia.",
    "Esimerkiksi voin kävellä töihin hyvällä säällä.",
    "Hyvä esimerkki tästä on lähikirjasto, joka järjestää maksuttomia tapahtumia.",
    "Omasta kokemuksestani voin sanoa, että suomea oppii harjoittelemalla.",
    "Olen huomannut, että lyhyet opiskelutuokiot toimivat hyvin.",
    "Olen oppinut, että virheistä voi oppia paljon.",
    "Minulla on kokemusta asiakaspalvelusta.",
    "Aikaisemmin asuin maalla, mutta nyt asun kaupungissa.",
    "Nykyään monet ihmiset tekevät osan työstään etänä.",
    "Viime aikoina olen lukenut enemmän suomenkielisiä kirjoja.",
    "Kun olin nuorempi, pelasin usein jalkapalloa ystävieni kanssa.",
    "Haluaisin kysyä, milloin seuraava kurssi alkaa.",
    "Haluaisin tietää, kuinka paljon kurssi maksaa.",
    "Voisitteko kertoa, missä tapaaminen järjestetään?",
    "Olisiko mahdollista siirtää tapaaminen ensi viikolle?",
    "Voisitteko auttaa minua täyttämään tämän lomakkeen?",
    "Tarvitsisin apua uuden asunnon etsimisessä.",
    "Haluaisin saada lisätietoja suomen kielen kurssista.",
    "Voisitteko lähettää minulle kurssin aikataulun?",
    "Olisin kiitollinen, jos voisitte vastata mahdollisimman pian.",
    "Kiitos vastauksestanne jo etukäteen.",
    "Haluaisin tehdä valituksen viallisesta kahvinkeittimestä.",
    "Olen pettynyt siihen, että tuote lakkasi toimimasta näin pian.",
    "Valitettavasti tilaamani paketti ei ole vielä saapunut.",
    "Tuote ei toimi kunnolla.",
    "Palvelu ei vastannut odotuksiani.",
    "Ongelma alkoi viime viikon maanantaina.",
    "Olen yrittänyt ratkaista ongelman. Otin yhteyttä asiakaspalveluun, mutta en ole vielä saanut vastausta.",
    "Ilmoitin asiasta viime viikolla. Tilanne ei ole muuttunut.",
    "Toivon, että asia ratkaistaan pian.",
    "Tuote on viallinen. Haluaisin saada rahani takaisin.",
    "Voisimme tavata kirjastossa lauantaina.",
    "Ehdotan, että järjestämme yhteisen siivouspäivän.",
    "Olisi hyvä, jos kaupat olisivat sunnuntaisin auki pidempään.",
    "Kannattaisi varata lääkäriaika mahdollisimman pian.",
    "Meidän pitäisi käyttää vähemmän kertakäyttömuovia.",
    "Aion osallistua suomen kielen kurssille syksyllä.",
    "Suunnittelen muuttavani lähemmäs työpaikkaani.",
    "Tarkoitukseni on suorittaa YKI-testi ensi vuonna.",
    "Haluaisin tulevaisuudessa työskennellä sairaanhoitajana.",
    "Toivon, että voin jatkaa opintojani ensi keväänä.",
    "Olen pahoillani, mutta en pääse tapaamiseen tänään.",
    "Anteeksi, että myöhästyin kokouksesta.",
    "Pahoittelen myöhäistä vastaustani.",
    "Valitettavasti en voi osallistua juhliin tänä viikonloppuna.",
    "En pääse tulemaan, koska olen sairaana.",
    "Minulle on tullut tärkeä meno.",
    "Minun täytyy lähteä kotiin aikaisemmin tänään.",
    "Minun on pakko perua tämän päivän tapaaminen.",
    "Voisimmeko sopia uuden ajan? Minulle sopisi ensi viikko.",
    "Kiitos ymmärryksestäsi.",
    "Lopuksi haluan kiittää kaikkia avusta.",
    "Yhteenvetona voidaan sanoa, että liikunta tukee hyvinvointia.",
    "Kaiken kaikkiaan elämä kaupungissa sopii minulle hyvin.",
    "Tästä syystä olen sitä mieltä, että joukkoliikennettä kannattaa kehittää.",
    "Mielestäni tämä on paras ratkaisu. Se sopii perheellemme.",
    "Toivottavasti tapaamme pian uudelleen.",
    "Odotan vastaustanne.",
    "Kiitos avustanne.",
    "Kirjeen lopetus: Ystävällisin terveisin, Minh.",
    "Viestin lopetus: Terveisin, Minh.",
)

STRUCTURE_SENTENCE_TRANSLATIONS = (
    "Theo tôi, việc học tiếng Phần Lan rất quan trọng.",
    "Tôi cho rằng mọi người nên vận động thường xuyên.",
    "Theo tôi, sẽ tốt hơn nếu ngày học bắt đầu muộn hơn một chút.",
    "Tôi tin rằng luyện tập giúp học tiếng Phần Lan.",
    "Tôi nghĩ rằng ai cũng có thể giúp bảo vệ môi trường bằng những việc nhỏ.",
    "Tôi cảm thấy khóa học này rất phù hợp với mình.",
    "Tôi đồng ý rằng việc đọc sách của trẻ em rất quan trọng.",
    "Tôi không đồng ý rằng ô tô luôn là phương tiện tốt nhất.",
    "Theo tôi, điều quan trọng nhất là dành thời gian nghỉ ngơi.",
    "Cá nhân tôi thích đi tàu hơn đi xe buýt.",
    "Tôi học tiếng Phần Lan vì tôi sống ở Phần Lan.",
    "Tôi đi xe buýt vì phương tiện này rẻ.",
    "Tôi vui vì đã có được công việc mới.",
    "Tôi học tiếng Phần Lan để có thể xoay xở trong cuộc sống hằng ngày.",
    "Tàu bị trễ. Vì vậy, tôi đến chỗ làm muộn.",
    "Đường trơn. Vì lý do này, tôi lái xe chậm hơn bình thường.",
    "Xe buýt chạy thường xuyên. Vì vậy, tôi dùng xe buýt để đi làm.",
    "Một lý do là phương tiện công cộng giúp tiết kiệm tiền.",
    "Lý do quan trọng nhất là tôi muốn dành nhiều thời gian hơn cho gia đình.",
    "Điều này là do vào mùa đông có ít ánh sáng ban ngày.",
    "Thứ nhất, tập thể dục cải thiện sức khỏe.",
    "Thứ hai, phương tiện công cộng giúp giảm ùn tắc.",
    "Thứ ba, học cùng nhau giúp tôi có thêm động lực.",
    "Ngoài ra, thư viện cung cấp một nơi yên tĩnh để học.",
    "Trẻ em cũng có thể tham gia bảo vệ môi trường.",
    "Tương tự, cha mẹ cũng có thể làm gương tốt.",
    "Mặt khác, làm việc từ xa có thể khiến người ta cảm thấy cô đơn.",
    "Tuy nhiên, luyện tập thường xuyên giúp ích cho việc học.",
    "Thay vào đó, tôi có thể đi làm bằng xe đạp.",
    "Cuối cùng, tôi muốn nói rằng những hành động nhỏ cũng có ý nghĩa.",
    "Một ưu điểm là làm việc từ xa giúp tiết kiệm thời gian.",
    "Một nhược điểm là ở nhà có thể khó tập trung.",
    "Việc phân loại rác có nhiều lợi ích cho môi trường. Điều này rất có ích.",
    "Dùng màn hình quá nhiều có thể ảnh hưởng xấu đến giấc ngủ của trẻ. Điều này có thể gây hại.",
    "Đi bộ giúp tâm trí thư giãn. Hoạt động này giúp thư giãn sau ngày làm việc.",
    "Khóa học trực tuyến giúp việc sắp xếp học tập vào sinh hoạt hằng ngày dễ dàng hơn.",
    "Công việc và gia đình đòi hỏi nhiều thời gian. Điều đó khiến việc lên kế hoạch hằng ngày khó hơn.",
    "Sử dụng thẻ đi lại giúp việc di chuyển thuận tiện. Nó tiết kiệm thời gian và tiền bạc.",
    "Thiếu ngủ làm giảm khả năng tập trung. Điều đó có thể gây ra vấn đề.",
    "Nấu ăn ở nhà có nhiều khía cạnh. Nó có cả ưu điểm lẫn nhược điểm.",
    "Ví dụ, khi thời tiết đẹp, tôi có thể đi bộ đến chỗ làm.",
    "Một ví dụ hay là thư viện gần nhà, nơi tổ chức các sự kiện miễn phí.",
    "Từ kinh nghiệm bản thân, tôi có thể nói rằng người ta học tiếng Phần Lan bằng cách luyện tập.",
    "Tôi nhận thấy những buổi học ngắn có hiệu quả tốt.",
    "Tôi đã học được rằng chúng ta có thể học hỏi rất nhiều từ những sai lầm.",
    "Tôi có kinh nghiệm trong lĩnh vực dịch vụ khách hàng.",
    "Trước đây tôi sống ở nông thôn, nhưng bây giờ tôi sống ở thành phố.",
    "Ngày nay, nhiều người làm một phần công việc từ xa.",
    "Gần đây, tôi đọc nhiều sách tiếng Phần Lan hơn.",
    "Khi còn nhỏ, tôi thường chơi bóng đá với bạn bè.",
    "Tôi muốn hỏi khóa học tiếp theo bắt đầu khi nào.",
    "Tôi muốn biết khóa học có giá bao nhiêu.",
    "Anh/chị có thể cho biết buổi gặp mặt được tổ chức ở đâu không?",
    "Có thể chuyển cuộc hẹn sang tuần sau được không?",
    "Anh/chị có thể giúp tôi điền mẫu đơn này không?",
    "Tôi cần được giúp đỡ tìm một căn hộ mới.",
    "Tôi muốn nhận thêm thông tin về khóa học tiếng Phần Lan.",
    "Anh/chị có thể gửi cho tôi lịch học của khóa học không?",
    "Tôi sẽ rất biết ơn nếu anh/chị có thể trả lời sớm nhất có thể.",
    "Xin cảm ơn trước về câu trả lời của anh/chị.",
    "Tôi muốn khiếu nại về chiếc máy pha cà phê bị lỗi.",
    "Tôi thất vọng vì sản phẩm ngừng hoạt động nhanh như vậy.",
    "Rất tiếc là gói hàng tôi đặt vẫn chưa đến.",
    "Sản phẩm không hoạt động bình thường.",
    "Dịch vụ không đáp ứng mong đợi của tôi.",
    "Vấn đề bắt đầu vào thứ Hai tuần trước.",
    "Tôi đã cố gắng giải quyết vấn đề. Tôi đã liên hệ dịch vụ khách hàng nhưng vẫn chưa nhận được phản hồi.",
    "Tôi đã thông báo vấn đề vào tuần trước. Tình hình vẫn không thay đổi.",
    "Tôi hy vọng vấn đề sẽ sớm được giải quyết.",
    "Sản phẩm bị lỗi. Tôi muốn được hoàn tiền.",
    "Chúng ta có thể gặp nhau ở thư viện vào thứ Bảy.",
    "Tôi đề xuất chúng ta tổ chức một ngày cùng nhau dọn vệ sinh.",
    "Sẽ tốt hơn nếu các cửa hàng mở cửa lâu hơn vào Chủ nhật.",
    "Bạn nên đặt lịch khám bác sĩ càng sớm càng tốt.",
    "Chúng ta nên sử dụng ít nhựa dùng một lần hơn.",
    "Tôi dự định tham gia khóa học tiếng Phần Lan vào mùa thu.",
    "Tôi đang lên kế hoạch chuyển nhà đến gần chỗ làm hơn.",
    "Mục đích của tôi là thi đỗ kỳ thi YKI vào năm tới.",
    "Trong tương lai, tôi muốn làm y tá.",
    "Tôi hy vọng mình có thể tiếp tục việc học vào mùa xuân tới.",
    "Tôi xin lỗi, nhưng hôm nay tôi không thể đến buổi hẹn.",
    "Xin lỗi vì tôi đã đến muộn cuộc họp.",
    "Tôi xin lỗi vì đã trả lời muộn.",
    "Rất tiếc, tôi không thể tham dự bữa tiệc cuối tuần này.",
    "Tôi không thể đến vì tôi bị ốm.",
    "Tôi có việc quan trọng đột xuất.",
    "Hôm nay tôi phải về nhà sớm hơn.",
    "Tôi buộc phải hủy cuộc hẹn hôm nay.",
    "Chúng ta có thể hẹn một thời gian mới vào tuần sau không?",
    "Cảm ơn bạn đã thông cảm.",
    "Cuối cùng, tôi muốn cảm ơn mọi người vì sự giúp đỡ.",
    "Tóm lại, có thể nói rằng tập thể dục hỗ trợ sức khỏe.",
    "Nhìn chung, cuộc sống thành phố rất phù hợp với tôi.",
    "Vì lý do này, tôi cho rằng nên phát triển phương tiện giao thông công cộng.",
    "Theo tôi, đây là giải pháp tốt nhất. Nó phù hợp với gia đình tôi.",
    "Hy vọng chúng ta sẽ sớm gặp lại.",
    "Tôi mong nhận được phản hồi của anh/chị.",
    "Cảm ơn sự giúp đỡ của anh/chị.",
    "Lời kết thư: Trân trọng, Minh.",
    "Lời kết tin nhắn: Thân mến, Minh.",
)


def load_writing_samples() -> list[dict]:
    text = WRITING_README.read_text(encoding="utf-8")
    pattern = re.compile(
        r"Ngày\s+(?P<number>\d+):\s*(?P<title>[^\n]+)\n\n"
        r"Chủ đề:\s*(?P<topic>[^\n]+)\n+"
        r"(?P<sample>.*?)(?=\nNgày\s+\d+:|\nPHẦN\s+\d+:|\Z)",
        re.DOTALL,
    )
    samples = []
    for match in pattern.finditer(text):
        number = int(match.group("number"))
        sample = match.group("sample").strip()
        if not sample:
            continue
        samples.append(
            {
                "number": number,
                "title": match.group("title").strip(),
                "topic": match.group("topic").strip(),
                "sample": sample,
            }
        )
    return samples


def load_sentence_structures() -> list[dict]:
    text = WRITING_README.read_text(encoding="utf-8")
    structures = []
    for match in re.finditer(
        r"^(\d+)\t([^\t\n]+)\t([^\n]+)$",
        text,
        re.MULTILINE,
    ):
        number = int(match.group(1))
        if not 1 <= number <= 100:
            continue
        structures.append(
            {
                "number": number,
                "structure": match.group(2).strip(),
                "meaning": match.group(3).strip(),
                "group": STRUCTURE_GROUPS[(number - 1) // 10],
            }
        )
    structures.sort(key=lambda item: item["number"])
    return structures


def make_fill_exercise(structure: str, structure_number: int) -> tuple[str, str]:
    if not 1 <= structure_number <= len(STRUCTURE_SENTENCES):
        raise ValueError(f"Unsupported writing structure number: {structure_number}")
    sentence = STRUCTURE_SENTENCES[structure_number - 1]
    target_phrase = structure.replace("...", "").strip()
    if "..." in structure:
        target_phrase = target_phrase.rstrip("?!.,")
    match = re.search(re.escape(target_phrase), sentence, flags=re.IGNORECASE)
    if match is None:
        raise ValueError(
            f"Example sentence for structure {structure_number} does not contain "
            "its target phrase."
        )
    answer = match.group(0)
    return re.sub(
        re.escape(answer),
        "___",
        sentence,
        count=1,
        flags=re.IGNORECASE,
    ), answer
