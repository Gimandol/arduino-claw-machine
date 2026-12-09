import math
import os
import zipfile
from xml.sax.saxutils import escape


def col_letter(idx: int) -> str:
    """1-based column index to Excel column letters."""
    res = ""
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        res = chr(65 + rem) + res
    return res


def visual_width(text: str) -> float:
    """Estimate character width in Excel column units (CJK ~= 1.9, ASCII ~= 1.0)."""
    w = 0.0
    for ch in text:
        code = ord(ch)
        if (
            0x1100 <= code <= 0x11FF
            or 0x2E80 <= code <= 0x9FFF
            or 0xAC00 <= code <= 0xD7AF
            or 0xF900 <= code <= 0xFAFF
            or 0xFE10 <= code <= 0xFE6F
            or 0xFF00 <= code <= 0xFF60
        ):
            w += 1.9
        else:
            w += 1.0
    return w


def calc_row_height(row_texts, col_widths, font_pt=10, min_h=24, line_h=15.5, pad=10):
    max_lines = 1
    for txt, cw in zip(row_texts, col_widths):
        if txt is None:
            continue
        s = str(txt)
        usable = max(cw - 3.0, 6.0)
        lines = 0
        for para in s.split("\n"):
            if not para:
                lines += 1
            else:
                lines += max(1, math.ceil(visual_width(para) / usable))
        if lines > max_lines:
            max_lines = lines
    return max(min_h, round(max_lines * line_h + pad, 1))


class SharedStrings:
    def __init__(self):
        self.strings = []
        self.index = {}

    def add(self, text: str) -> int:
        if text not in self.index:
            self.index[text] = len(self.strings)
            self.strings.append(text)
        return self.index[text]

    def to_xml(self) -> str:
        items = []
        for s in self.strings:
            esc = escape(s)
            preserve = ' xml:space="preserve"' if (s.startswith(" ") or s.endswith(" ") or "\n" in s) else ""
            items.append(f"<si><t{preserve}>{esc}</t></si>")
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            f'<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            f'count="{len(self.strings)}" uniqueCount="{len(self.strings)}">'
            + "".join(items)
            + "</sst>"
        )


def build_styles_xml() -> str:
    # Fonts:
    # 0: Default Malgun Gothic 10pt #1E293B
    # 1: Title white bold 14pt
    # 2: Subtitle dark navy 9.5pt
    # 3: Header white bold 10pt
    # 4: Bold dark 10pt
    # 5: Green bold 9.5pt (#137333)
    # 6: Amber bold 9.5pt (#9A5B00)
    # 7: Blue bold 9.5pt (#1967D2)
    # 8: Red bold 9.5pt (#C5221F)
    # 9: Note section header bold 10.5pt (#1B365D)
    # 10: Subtle italic/gray 9pt (#475569)
    fonts = [
        '<font><sz val="10"/><color rgb="FF1E293B"/><name val="Malgun Gothic"/></font>',
        '<font><b/><sz val="14"/><color rgb="FFFFFFFF"/><name val="Malgun Gothic"/></font>',
        '<font><sz val="9.5"/><color rgb="FF1E3A5F"/><name val="Malgun Gothic"/></font>',
        '<font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Malgun Gothic"/></font>',
        '<font><b/><sz val="10"/><color rgb="FF1E293B"/><name val="Malgun Gothic"/></font>',
        '<font><b/><sz val="9.5"/><color rgb="FF137333"/><name val="Malgun Gothic"/></font>',
        '<font><b/><sz val="9.5"/><color rgb="FF9A5B00"/><name val="Malgun Gothic"/></font>',
        '<font><b/><sz val="9.5"/><color rgb="FF1967D2"/><name val="Malgun Gothic"/></font>',
        '<font><b/><sz val="9.5"/><color rgb="FFC5221F"/><name val="Malgun Gothic"/></font>',
        '<font><b/><sz val="10.5"/><color rgb="FF1B365D"/><name val="Malgun Gothic"/></font>',
        '<font><sz val="9"/><color rgb="FF475569"/><name val="Malgun Gothic"/></font>',
    ]

    # Fills:
    # 0: none
    # 1: gray125 (required by Excel)
    # 2: Title navy (#1B365D)
    # 3: Subtitle light blue-gray (#EEF3F8)
    # 4: Table header navy (#2C5282)
    # 5: White (#FFFFFF)
    # 6: Zebra light gray (#F8FAFC)
    # 7: Cat control/display (#EBF5FB)
    # 8: Cat input/sensor (#E8F8F5)
    # 9: Cat output/drive (#FEF5E7)
    # 10: Cat power/protection (#FDEDEC)
    # 11: Cat mechanical (#F2F4F7)
    # 12: Status green (#E6F4EA)
    # 13: Status amber (#FEF7E0)
    # 14: Status blue (#E8F0FE)
    # 15: Status red (#FCE8E6)
    # 16: Note box header (#DCE6F2)
    # 17: Note box body (#F8FAFC)
    fill_colors = [
        None,
        "gray125",
        "FF1B365D",
        "FFEEF3F8",
        "FF2C5282",
        "FFFFFFFF",
        "FFF8FAFC",
        "FFEBF5FB",
        "FFE8F8F5",
        "FFFEF5E7",
        "FFFDEDEC",
        "FFF2F4F7",
        "FFE6F4EA",
        "FFFEF7E0",
        "FFE8F0FE",
        "FFFCE8E6",
        "FFDCE6F2",
        "FFF8FAFC",
    ]
    fills = []
    for fc in fill_colors:
        if fc is None:
            fills.append('<fill><patternFill patternType="none"/></fill>')
        elif fc == "gray125":
            fills.append('<fill><patternFill patternType="gray125"/></fill>')
        else:
            fills.append(f'<fill><patternFill patternType="solid"><fgColor rgb="{fc}"/><bgColor indexed="64"/></patternFill></fill>')

    # Borders:
    # 0: none
    # 1: thin gray all sides (#CBD5E1)
    # 2: header border (thin gray + medium bottom #1B365D)
    # 3: note box border (thin #94A3B8)
    borders = [
        "<border><left/><right/><top/><bottom/><diagonal/></border>",
        (
            '<border>'
            '<left style="thin"><color rgb="FFCBD5E1"/></left>'
            '<right style="thin"><color rgb="FFCBD5E1"/></right>'
            '<top style="thin"><color rgb="FFCBD5E1"/></top>'
            '<bottom style="thin"><color rgb="FFCBD5E1"/></bottom>'
            '<diagonal/></border>'
        ),
        (
            '<border>'
            '<left style="thin"><color rgb="FF1B365D"/></left>'
            '<right style="thin"><color rgb="FF1B365D"/></right>'
            '<top style="thin"><color rgb="FF1B365D"/></top>'
            '<bottom style="medium"><color rgb="FF1B365D"/></bottom>'
            '<diagonal/></border>'
        ),
        (
            '<border>'
            '<left style="thin"><color rgb="FF94A3B8"/></left>'
            '<right style="thin"><color rgb="FF94A3B8"/></right>'
            '<top style="thin"><color rgb="FF94A3B8"/></top>'
            '<bottom style="thin"><color rgb="FF94A3B8"/></bottom>'
            '<diagonal/></border>'
        ),
    ]

    # CellXfs (style indices):
    # 0: default
    # 1: Title banner (font 1, fill 2, border 0, left/center)
    # 2: Subtitle banner (font 2, fill 3, border 1, left/center, wrap)
    # 3: Table header (font 3, fill 4, border 2, center/center, wrap)
    # 4: Data center white (font 0, fill 5, border 1, center/center, wrap)
    # 5: Data left white (font 0, fill 5, border 1, left/center, wrap)
    # 6: Data left bold white (font 4, fill 5, border 1, left/center, wrap)
    # 7: Data center bold white (font 4, fill 5, border 1, center/center, wrap)
    # 8: Data center zebra (font 0, fill 6, border 1, center/center, wrap)
    # 9: Data left zebra (font 0, fill 6, border 1, left/center, wrap)
    # 10: Data left bold zebra (font 4, fill 6, border 1, left/center, wrap)
    # 11: Data center bold zebra (font 4, fill 6, border 1, center/center, wrap)
    # 12: Cat control/display (font 4, fill 7, border 1, center/center, wrap)
    # 13: Cat input/sensor (font 4, fill 8, border 1, center/center, wrap)
    # 14: Cat output/drive (font 4, fill 9, border 1, center/center, wrap)
    # 15: Cat power/protection (font 4, fill 10, border 1, center/center, wrap)
    # 16: Cat mechanical (font 4, fill 11, border 1, center/center, wrap)
    # 17: Status green (font 5, fill 12, border 1, center/center, wrap)
    # 18: Status amber (font 6, fill 13, border 1, center/center, wrap)
    # 19: Status blue (font 7, fill 14, border 1, center/center, wrap)
    # 20: Status red (font 8, fill 15, border 1, center/center, wrap)
    # 21: Note box header (font 9, fill 16, border 3, left/center, wrap)
    # 22: Note box item (font 0, fill 17, border 3, left/center, wrap)
    # 23: Footer / legend text (font 10, fill 5, border 0, left/center, wrap)
    # 24: Summary bar label (font 9, fill 3, border 1, center/center, wrap)
    xfs = [
        (0, 0, 0, "left", "center", False),
        (1, 2, 0, "left", "center", True),
        (2, 3, 1, "left", "center", True),
        (3, 4, 2, "center", "center", True),
        (0, 5, 1, "center", "center", True),
        (0, 5, 1, "left", "center", True),
        (4, 5, 1, "left", "center", True),
        (4, 5, 1, "center", "center", True),
        (0, 6, 1, "center", "center", True),
        (0, 6, 1, "left", "center", True),
        (4, 6, 1, "left", "center", True),
        (4, 6, 1, "center", "center", True),
        (4, 7, 1, "center", "center", True),
        (4, 8, 1, "center", "center", True),
        (4, 9, 1, "center", "center", True),
        (4, 10, 1, "center", "center", True),
        (4, 11, 1, "center", "center", True),
        (5, 12, 1, "center", "center", True),
        (6, 13, 1, "center", "center", True),
        (7, 14, 1, "center", "center", True),
        (8, 15, 1, "center", "center", True),
        (9, 16, 3, "left", "center", True),
        (0, 17, 3, "left", "center", True),
        (10, 5, 0, "left", "center", True),
        (9, 3, 1, "center", "center", True),
    ]

    xf_xml = []
    for f_id, fill_id, b_id, halign, valign, wrap in xfs:
        w = ' wrapText="1"' if wrap else ""
        xf_xml.append(
            f'<xf numFmtId="0" fontId="{f_id}" fillId="{fill_id}" borderId="{b_id}" xfId="0" '
            f'applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">'
            f'<alignment horizontal="{halign}" vertical="{valign}"{w}/>'
            f"</xf>"
        )

    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<fonts count="{len(fonts)}">{"".join(fonts)}</fonts>'
        f'<fills count="{len(fills)}">{"".join(fills)}</fills>'
        f'<borders count="{len(borders)}">{"".join(borders)}</borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        f'<cellXfs count="{len(xf_xml)}">{"".join(xf_xml)}</cellXfs>'
        '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
        "</styleSheet>"
    )


def make_sheet_xml(
    ss: SharedStrings,
    col_widths,
    rows,
    merges,
    freeze_row: int,
    autofilter_ref: str,
    orientation: str = "landscape",
    fit_to_height: int = 0,
    tab_selected: int = 0,
):
    """
    rows: list of dicts:
      {
        "row_idx": 1-based int,
        "height": float,
        "cells": [(col_1based, value, style_idx, is_num), ...]
      }
    """
    cols_xml = "".join(
        f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>'
        for i, w in enumerate(col_widths, start=1)
    )

    row_xmls = []
    for r in rows:
        r_idx = r["row_idx"]
        ht = r["height"]
        cells_str = []
        for c_idx, val, s_idx, is_num in r["cells"]:
            ref = f"{col_letter(c_idx)}{r_idx}"
            if val is None or val == "":
                cells_str.append(f'<c r="{ref}" s="{s_idx}"/>')
            elif is_num:
                cells_str.append(f'<c r="{ref}" s="{s_idx}"><v>{val}</v></c>')
            else:
                sst_id = ss.add(str(val))
                cells_str.append(f'<c r="{ref}" s="{s_idx}" t="s"><v>{sst_id}</v></c>')
        row_xmls.append(f'<row r="{r_idx}" ht="{ht}" customHeight="1">{"".join(cells_str)}</row>')

    merge_xml = ""
    if merges:
        merge_items = "".join(f'<mergeCell ref="{m}"/>' for m in merges)
        merge_xml = f'<mergeCells count="{len(merges)}">{merge_items}</mergeCells>'

    af_xml = f'<autoFilter ref="{autofilter_ref}"/>' if autofilter_ref else ""

    top_left = f"A{freeze_row + 1}"
    sheet_views = (
        "<sheetViews>"
        f'<sheetView tabSelected="{tab_selected}" workbookViewId="0">'
        f'<pane ySplit="{freeze_row}" topLeftCell="{top_left}" activePane="bottomLeft" state="frozen"/>'
        f'<selection pane="bottomLeft" activeCell="{top_left}" sqref="{top_left}"/>'
        "</sheetView>"
        "</sheetViews>"
    )

    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>'
        f"{sheet_views}"
        '<sheetFormatPr defaultRowHeight="20"/>'
        f"<cols>{cols_xml}</cols>"
        f"<sheetData>{''.join(row_xmls)}</sheetData>"
        f"{af_xml}"
        f"{merge_xml}"
        '<pageMargins left="0.4" right="0.4" top="0.5" bottom="0.5" header="0.2" footer="0.2"/>'
        f'<pageSetup paperSize="9" orientation="{orientation}" fitToWidth="1" fitToHeight="{fit_to_height}"/>'
        "</worksheet>"
    )


def build_bom_sheet(ss: SharedStrings):
    col_widths = [6, 17, 26, 28, 16, 32, 58, 22]

    cat_style = {
        "제어 / 制御": 12,
        "표시 / 表示": 12,
        "입력 / 入力": 13,
        "센서 / センサー": 13,
        "출력 / 出力": 14,
        "구동 / 駆動": 14,
        "전원 / 電源": 15,
        "보호 / 保護": 15,
        "기구 / 機構": 16,
    }
    status_style = {
        "필수 / 必須": 17,
        "사양 확인 후 결정 / 仕様確認後に決定": 18,
        "제작 필요 / 製作が必要": 19,
        "추가 확인 / 要確認": 20,
    }

    items = [
        (
            1,
            "제어 / 制御",
            "Arduino Uno R3",
            "Arduino Uno R3",
            1,
            "메인 제어 보드 (모든 입력·센서 신호 처리 및 모터·솔레노이드·LCD·부저 제어)\nメイン制御ボード（全入力・センサー信号処理および駆動・表示制御）",
            "[설계 권장] 디지털 D2~D13, 아날로그 A0~A5 사용 (D0/D1은 USB 시리얼용 비움).\n"
            "[주의] 외부 모터 및 솔레노이드 전원을 Arduino 5V 핀에서 절대 공급하지 말 것.\n"
            "[주의] 외부 전원 및 모터 드라이버와 GND 공통 연결 필수.\n"
            "【設計推奨】D2〜D13・A0〜A5を使用（D0/D1はUSBシリアル用に未使用）。\n"
            "【注意】外部モーター・ソレノイド電源をArduino 5Vピンから供給しないこと。GND共通接続必須。",
            "필수 / 必須",
        ),
        (
            2,
            "표시 / 表示",
            "1602 문자 LCD",
            "1602 キャラクタLCD",
            1,
            "남은 시간, 점수 및 게임 상태 표시\n残り時間・スコア・ゲーム状態の表示",
            "[설계 권장] 16열×2행 문자 디스플레이. 뒷면에 I2C 백팩 모듈을 장착하여 사용.\n"
            "[실물 확인 필요] 동작 전압(일반적으로 5V) 및 I2C 백팩 모듈과의 핀 호환성 확인.\n"
            "【設計推奨】16桁×2行キャラクタLCD。背面にI2Cバックパックを装着して使用。\n"
            "【実物確認必要】動作電圧（一般的に5V）およびI2Cバックパックとのピン互換性を確認。",
            "필수 / 必須",
        ),
        (
            3,
            "표시 / 表示",
            "LCD용 I2C 백팩 모듈 (KKHMF / PCF8574T)",
            "LCD用 I2Cシリアルインタフェースモジュール（KKHMF / PCF8574T）",
            1,
            "1602 LCD 뒷면 장착용 I2C 통신 변환 (A4/A5 연결)\n1602 LCD背面装着用 I2C通信変換（A4/A5接続）",
            "[확정 제품 사양 (KKHMF / PCF8574T, 2026-12-09 실물 수령)] HW-61 기판 / 동작전압: 5V / 1602·2004 LCD 호환 / A0~A2 오픈 → 기본 I2C 주소: 0x27 (0x20~0x27 변경 가능) / 4핀(GND·VCC·SDA·SCL).\n"
            "[설계 권장] 대비(Contrast) 조절용 반고정저항(3362) 및 백라이트 점퍼 핀 탑재. 2개입 수령 완료(1개 사용 + 1개 예비). 통전 I2C 스캔(TST-LCD-01) 실측 확인 예정.\n"
            "【確定製品仕様（KKHMF / PCF8574T・2026-12-09実物受領）】HW-61基板 / 電源電圧5V / 1602・2004 LCD互換 / A0〜A2オープン→デフォルトI2Cアドレス0x27。\n"
            "【設計推奨】コントラスト調整用半固定抵抗・バックライト用ジャンパ搭載。2個セット受領済み（1個使用＋1個予備）、通電I2Cスキャン（TST-LCD-01）実施予定。",
            "필수 / 必須",
        ),
        (
            4,
            "입력 / 入力",
            "아날로그 조이스틱 모듈",
            "アナログジョイスティックモジュール",
            1,
            "크레인 X축·Y축 이동 조작\nクレーンX軸・Y軸の移動操作",
            "[설계 권장] 2축 아날로그 출력 (HORZ→A0, VERT→A1). 동작 전압 5V.\n"
            "[실물 확인 필요] 중립 위치 출력값(데드존 설정용) 및 X/Y축 이동 방향 확인.\n"
            "【設計推奨】2軸アナログ出力（HORZ→A0、VERT→A1）、動作電圧5V。\n"
            "【実物確認必要】中立位置の出力値（デッドゾーン設定）および軸の向きを確認。",
            "필수 / 必須",
        ),
        (
            5,
            "입력 / 入力",
            "푸시버튼",
            "プッシュボタン",
            2,
            "START 버튼(D2) 및 GRAB/RELEASE 버튼(D3) 입력\nSTARTボタン（D2）・GRAB/RELEASEボタン（D3）入力",
            "[설계 권장] 모멘터리(Momentary) 타입 2개. Arduino 내부 풀업(INPUT_PULLUP) 사용 시 별도 풀업 저항 불필요.\n"
            "[실물 확인 필요] 접점 구성(NO/NC) 및 소프트웨어 채터링(바운싱) 방지 처리 확인.\n"
            "【設計推奨】モーメンタリ型×2個。Arduino内部プルアップ使用時は外部抵抗不要。\n"
            "【実物確認必要】接点構成（NO/NC）およびチャタリング対策を確認。",
            "필수 / 必須",
        ),
        (
            6,
            "센서 / センサー",
            "TCRT5000 반사형 적외선 센서 모듈",
            "TCRT5000 反射型赤外線センサーモジュール",
            3,
            "득점 구멍(3개소)별 구슬 감지 (D4, D5, D6)\n得点穴（3箇所）ごとの玉の検知（D4・D5・D6）",
            "[제품 페이지 확인 사양 (Alpha 3D Lab 기준)] 센서: TCRT5000 반사형 적외선 / 동작전압: 5V / 표기 검출거리: 1~25mm / 출력: 디지털 OUT(0/1).\n"
            "[실물 확인 필요] 표기 검출거리는 참고값이며 구슬 색상·표면 반사율·설치 거리·감도 설정에 따라 달라지므로 실제 구슬로 감도 테스트 필수.\n"
            "[실물 확인 필요] 감지 시 출력 극성(HIGH/LOW)은 제품명만으로 단정하지 말고 실물 확인 후 코드 반영.\n"
            "[설계 권장] 발광부·수광부의 반사 경로를 막지 않도록 설치하고, 차광 커버 미사용(맨 구멍) 구성이므로 실제 실내 조명 아래에서 가변저항 감도 조정 필수.\n"
            "【製品ページ記載仕様】TCRT5000反射型IR / 動作電圧5V / 表記検出距離1〜25mm / デジタルOUT(0/1)。\n"
            "【実物確認必要】検出距離は参考値。実際の玉で感度テストおよび出力極性（HIGH/LOW）の実測必須。発光・受光の反射経路を塞がないこと。",
            "필수 / 必須",
        ),
        (
            7,
            "출력 / 出力",
            "패시브 부저",
            "パッシブブザー",
            1,
            "득점 및 게임 상태 알림음 출력 (A2)\n得点およびゲーム状態の通知音出力（A2）",
            "[설계 권장] 주파수 제어가 가능한 패시브(무발진) 타입. Arduino A2 핀에 연결.\n"
            "[실물 확인 필요] 동작 전압(5V) 및 소비 전류가 Arduino 핀 허용 범위 이내인지 실물 확인.\n"
            "【設計推奨】周波数制御が可能なパッシブ型（Arduino A2ピン接続）。\n"
            "【実物確認必要】動作電圧（5V）および消費電流がArduinoピン許容範囲内か確認。",
            "필수 / 必須",
        ),
        (
            8,
            "출력 / 出力",
            "릴레이 모듈",
            "リレーモジュール",
            1,
            "솔레노이드 전원 ON/OFF 스위칭 제어 (D13)\nソレノイド電源のON/OFFスイッチング制御（D13）",
            "[설계 권장] Arduino D13으로 제어하며, 솔레노이드 실제 전원은 릴레이 접점 측에서 별도 공급.\n"
            "[실물 확인 필요] 릴레이 접점의 DC 전압 및 유도성 부하 전류 정격, 트리거 논리(Active HIGH/LOW), 자체 보호회로 유무 확인.\n"
            "【設計推奨】Arduino D13で制御し、ソレノイド実電源はリレー接点側から供給。\n"
            "【実物確認必要】リレー接点のDC電圧・誘導性負荷電流定格、トリガー論理、保護回路の有無を確認。",
            "사양 확인 후 결정 / 仕様確認後に決定",
        ),
        (
            9,
            "구동 / 駆動",
            "L298N 모터 드라이버 모듈",
            "L298N モータードライバーモジュール",
            2,
            "X/Y축(#1) 및 Z축(#2, 1채널 사용) 모터 제어\nX/Y軸（#1）およびZ軸（#2、1ch使用）モーター制御",
            "[설계 권장] #1: X축(D7/D8), Y축(D9/D10) / #2: Z축(D11/D12, 나머지 1채널 미사용). ENA/ENB는 고정 속도 운전 전제(점퍼 확인).\n"
            "[중요·실물 확인 필요] 모터의 정격전류와 기동전류가 드라이버 허용 범위 내인지 반드시 확인.\n"
            "[중요·설계 권장] L298N의 내부 전압 강하 및 연속 운전 시 방열판 발열 문제를 반드시 확인.\n"
            "【設計推奨】#1はX/Y軸、#2はZ軸（1chのみ使用、残り1ch未使用）。ENA/ENBは固定速度前提（ジャンパ確認）。\n"
            "【重要・要確認】モーターの定格電流・起動電流が許容範囲内か確認。電圧降下・発熱問題も確認必須。",
            "필수 / 必須",
        ),
        (
            10,
            "구동 / 駆動",
            "DC 기어드 모터",
            "DCギヤードモーター",
            3,
            "X축·Y축·Z축 구동 (각 축 1개)\nX軸・Y軸・Z軸の駆動（各軸1個）",
            "[실물 확인 필요] 실제 모터 사양 미확정 — 정격전압, 정격전류, 기동전류(스톨 전류), 감속비를 반드시 확인 후 선정 (임의 수치 가정 금지).\n"
            "[설계 권장] L298N 허용 전류 범위 및 기구 부하에 적합한 제품으로 선정.\n"
            "【実物確認必要】仕様未確定のため、定格電圧・定格電流・起動電流（ストール電流）・減速比を確認後に選定（任意数値の仮定禁止）。\n"
            "【設計推奨】L298Nの許容電流および機構負荷に適合する製品を選定。",
            "사양 확인 후 결정 / 仕様確認後に決定",
        ),
        (
            11,
            "구동 / 駆動",
            "타카하 기공 푸시 솔레노이드 (CBS12400320)",
            "タカハ機工 プッシュソレノイド（CBS12400320）",
            1,
            "구슬 파지(GRAB) 및 해제(RELEASE)\n玉の把持（GRAB）および解放（RELEASE）",
            "[실물 수령·사양 확정 (2026-12-09, MonotaRO 40638439)] 코일 저항 32Ω / DC 12V 구동 시 0.375A(4.5W), 100% 연속 통전 가능(권장) / DC 24V 구동 시 0.75A(18W), 통전율 25% 이하 제한(연속 ON 금지).\n"
            "[기구 치수] 프레임 24×29×40 mm, 플런저 φ12 mm, 약 148 g, 표준 스트로크 10 mm(최대 16 mm), 12V 연속 기준 약 1.80 N(@10 mm), 양면 4×M3 탭, M3 푸시바+리턴 스프링. 실기 파지력·발열(TST-SOL-03) 확인 예정.\n"
            "【実物受領・仕様確定（2026-12-09・注文コード40638439）】コイル抵抗32Ω / DC12V駆動時0.375A（4.5W）・100%連続通電可（推奨）/ DC24V時は通電率25%以下。\n"
            "【外形・推力】24×29×40 mm、φ12 mm、約148 g、標準ストローク10 mm（約1.80 N @12V）。実機把持力・発熱検証（TST-SOL-03）は実施予定。",
            "필수 / 必須",
        ),
        (
            12,
            "전원 / 電源",
            "모터용 외부 DC 전원",
            "モーター用外部DC電源",
            1,
            "DC 모터 3개 및 L298N 드라이버 2개 전원 공급\nDCモーター3個およびL298N 2個の電源供給",
            "[실물 확인 필요] 실제 전압·전류 미확정 — 모터 정격전압(L298N 전압 강하 고려) 및 기동전류에 맞춰 선정 (임의 수치 기입 금지).\n"
            "[설계 권장] Arduino 5V와 분리하되 GND 공통 연결. 솔레노이드 전원과의 통합 여부는 전압·전류 용량·노이즈 영향 확인 후 결정.\n"
            "【実物確認必要】電圧・電流は未確定。モーター定格（L298N電圧降下含む）と起動電流に基づき選定。\n"
            "【設計推奨】Arduino 5Vと分離しGND共通接続。ソレノイド電源との統合可否は電圧・容量・ノイズ確認後に決定。",
            "사양 확인 후 결정 / 仕様確認後に決定",
        ),
        (
            13,
            "전원 / 電源",
            "솔레노이드용 DC 전원",
            "ソレノイド用DC電源",
            1,
            "릴레이 접점 측 솔레노이드 구동 전원 공급\nリレー接点側のソレノイド駆動電源供給",
            "[사양 확정] CBS12400320 연속 통전 기준 DC 12V / 0.375A 필요 → DC 12V 1A 이상 정격 전원 권장.\n"
            "[실물 확인 필요] 모터용 전원과 통합 가능한지는 모터 전원 전압·전류 용량 및 노이즈 영향을 확인한 뒤 결정.\n"
            "【仕様確定】CBS12400320連続通電にはDC12V・0.375Aが必要（DC12V 1A以上推奨）。\n"
            "【設計推奨】モーター用電源との統合可否はモーター電源仕様・容量・ノイズ影響を確認後に決定。",
            "사양 확인 후 결정 / 仕様確認後に決定",
        ),
        (
            14,
            "보호 / 保護",
            "DC 솔레노이드용 플라이백 다이오드",
            "DCソレノイド用フライバックダイオード",
            1,
            "DC 솔레노이드 코일 차단 시 역기전력 억제\nDCソレノイド遮断時の逆起電力抑制",
            "[필수 장착] 수령한 CBS12400320은 내장 다이오드가 없는 2선식 코일이므로 외부 플라이백 다이오드(예: 1N4007 등) 장착 필수.\n"
            "[주의] 다이오드의 정격(역전압·전류) 및 극성(역병렬 연결: 캐소드→+, 애노드→-)을 반드시 확인하여 설치.\n"
            "【必須装着】受領したCBS12400320は保護ダイオード非内蔵の2線式コイルのため、外部フライバックダイオード（1N4007等）の逆並列接続が必須。極性・定格を必ず確認。",
            "필수 / 必須",
        ),
        (
            15,
            "기구 / 機構",
            "센서 고정 브래킷 (차광 커버 미사용)",
            "センサー固定ブラケット（遮光カバーなし）",
            "3세트 / 3セット",
            "득점 구멍별 TCRT5000 고정 (맨 구멍 구성)\n得点穴ごとのTCRT5000固定（遮光カバーなし・素穴構成）",
            "[설계 권장] 차광 커버 없이 맨 구멍으로 구성. 반사형 센서의 발광부·수광부 반사 경로를 가리지 않도록 고정하며, 실제 실내 조명 환경에서 감도(반고정저항) 조정 필수.\n"
            "[실물 확인 필요] 실제 득점 구멍 치수 및 구슬 크기에 맞춰 고정 위치·거리 조정.\n"
            "【設計推奨】遮光カバーなしの素穴構成。発光・受光部の反射経路を塞がない位置に固定し、実環境の室内光下で感度調整を行うこと。",
            "제작 필요 / 製作が必要",
        ),
        (
            16,
            "기구 / 機構",
            "모터 및 드라이버 고정 부품",
            "モーター・ドライバー固定部品",
            "적당량 (설계 후 결정)\n適量（設計後に決定）",
            "모터·드라이버·기판 고정 (볼트, 너트, 스페이서, 브래킷 등)\nモーター・ドライバー・基板の固定（ボルト・ナット・スペーサー等）",
            "[실물 확인 필요] 실제 프레임 구조와 선정된 모터·모듈 치수에 따라 규격 및 수량이 달라지므로 기구 설계 완료 후 결정.\n"
            "[설계 권장] 기판 하부 단락 방지용 절연 스페이서 사용 권장.\n"
            "【実物確認必要】フレーム構造や選定部品の寸法により数量が変わるため、設計後に確定（絶縁スペーサー推奨）。",
            "제작 필요 / 製作が必要",
        ),
    ]

    rows = []
    merges = ["A1:H1", "A2:H2"]

    # Row 1: Title
    rows.append(
        {
            "row_idx": 1,
            "height": 34,
            "cells": [(1, "Arduino 크레인 게임 실제 제작용 부품 리스트 (BOM) / Arduino クレーンゲーム 実機製作 部品リスト (BOM)", 1, False)]
            + [(c, "", 1, False) for c in range(2, 9)],
        }
    )
    # Row 2: Subtitle
    sub_text = (
        "제어 보드: Arduino Uno R3 | 구동: DC 기어드 모터 3축(L298N×2) + 솔레노이드(릴레이) | "
        "※ Wokwi 시험용 부품(방향표시 LED 6개, 릴레이 LED 1개, 220Ω 저항 7개, 브레드보드, 점퍼 와이어, 일반 배선재·커넥터)은 제외됨\n"
        "制御ボード: Arduino Uno R3 | 駆動: DCギヤードモーター3軸(L298N×2)＋ソレノイド(リレー) | "
        "※ Wokwi検証用部品（試験用LED・220Ω抵抗・ブレッドボード・ジャンパワイヤ・一般配線材等）は除外済み"
    )
    rows.append(
        {
            "row_idx": 2,
            "height": 34,
            "cells": [(1, sub_text, 2, False)] + [(c, "", 2, False) for c in range(2, 9)],
        }
    )
    # Row 3: Spacer
    rows.append({"row_idx": 3, "height": 8, "cells": [(c, "", 0, False) for c in range(1, 9)]})

    # Row 4: Table Headers
    headers = [
        "No.",
        "분류 / 分類",
        "부품명 (한국어)",
        "部品名（日本語）",
        "수량 / 数量",
        "용도 / 用途",
        "사양 및 확인 사항 / 仕様・確認事項",
        "구분 / 状態",
    ]
    rows.append(
        {
            "row_idx": 4,
            "height": 30,
            "cells": [(i, h, 3, False) for i, h in enumerate(headers, start=1)],
        }
    )

    # Data rows (Row 5 ~ 20)
    for idx, item in enumerate(items):
        r_idx = 5 + idx
        no, cat, name_kr, name_jp, qty, usage, spec, status = item
        zebra = idx % 2 == 1
        s_center = 8 if zebra else 4
        s_left = 9 if zebra else 5
        s_left_bold = 10 if zebra else 6
        s_center_bold = 11 if zebra else 7
        s_cat = cat_style[cat]
        s_stat = status_style[status]

        is_qty_num = isinstance(qty, int)
        row_texts = [str(no), cat, name_kr, name_jp, str(qty), usage, spec, status]
        ht = calc_row_height(row_texts, col_widths, min_h=34, line_h=15.0, pad=10)

        rows.append(
            {
                "row_idx": r_idx,
                "height": ht,
                "cells": [
                    (1, no, s_center_bold, True),
                    (2, cat, s_cat, False),
                    (3, name_kr, s_left_bold, False),
                    (4, name_jp, s_left, False),
                    (5, qty, s_center_bold, is_qty_num),
                    (6, usage, s_left, False),
                    (7, spec, s_left, False),
                    (8, status, s_stat, False),
                ],
            }
        )

    # Row 21: Blank spacer
    rows.append({"row_idx": 21, "height": 10, "cells": [(c, "", 0, False) for c in range(1, 9)]})

    # Row 22: Summary / Legend bar
    merges.append("A22:H22")
    legend = (
        "총 16개 품목 (필수 10 / 사양 확인 후 결정 4 / 제작 필요 2)  |  "
        "計 16品目（必須 10 / 仕様確認後に決定 4 / 製作が必要 2）  —  "
        "※ TCRT5000 참고 링크: https://alpha3dlab.com/products/tcrt5000-ir-sensor-5v-1-way-line-tracking-module"
    )
    rows.append(
        {
            "row_idx": 22,
            "height": 26,
            "cells": [(1, legend, 24, False)] + [(c, "", 24, False) for c in range(2, 9)],
        }
    )

    return make_sheet_xml(
        ss=ss,
        col_widths=col_widths,
        rows=rows,
        merges=merges,
        freeze_row=4,
        autofilter_ref="A4:H20",
        orientation="landscape",
        tab_selected=1,
    )


def build_pinmap_sheet(ss: SharedStrings):
    col_widths = [7, 28, 16, 28, 56]

    pin_rows = [
        (1, "조이스틱 X축 / ジョイスティック X軸", "A0", "Joystick HORZ", "아날로그 입력 (크레인 X축 좌우 조작)\nアナログ入力（クレーンX軸 左右操作）"),
        (2, "조이스틱 Y축 / ジョイスティック Y軸", "A1", "Joystick VERT", "아날로그 입력 (크레인 Y축 전후 조작)\nアナログ入力（クレーンY軸 前後操作）"),
        (3, "START 버튼 / STARTボタン", "D2", "Push Button", "디지털 입력 (게임 시작)\nデジタル入力（ゲーム開始）"),
        (4, "GRAB/RELEASE 버튼 / GRAB・RELEASEボタン", "D3", "Push Button", "디지털 입력 (구슬 파지/해제 전환)\nデジタル入力（玉の把持・解放切替）"),
        (5, "득점 센서 1 / 得点センサー 1", "D4", "TCRT5000 OUT", "디지털 입력 (득점 구멍 1 / 감지 논리 HIGH·LOW 실물 확인 필요)\nデジタル入力（得点穴1 / 出力論理は実物確認必要）"),
        (6, "득점 센서 2 / 得点センサー 2", "D5", "TCRT5000 OUT", "디지털 입력 (득점 구멍 2 / 감지 논리 HIGH·LOW 실물 확인 필요)\nデジタル入力（得点穴2 / 出力論理は実物確認必要）"),
        (7, "득점 센서 3 / 得点センサー 3", "D6", "TCRT5000 OUT", "디지털 입력 (득점 구멍 3 / 감지 논리 HIGH·LOW 실물 확인 필요)\nデジタル入力（得点穴3 / 出力論理は実物確認必要）"),
        (8, "X축 모터 / X軸モーター", "D7 / D8", "L298N #1 IN1 / IN2", "디지털 출력 (L298N #1 첫 번째 채널, ENA 고정 속도 운전 전제)\nデジタル出力（L298N #1 第1ch、ENA固定速度運転前提）"),
        (9, "Y축 모터 / Y軸モーター", "D9 / D10", "L298N #1 IN3 / IN4", "디지털 출력 (L298N #1 두 번째 채널, ENB 고정 속도 운전 전제)\nデジタル出力（L298N #1 第2ch、ENB固定速度運転前提）"),
        (10, "Z축 모터 / Z軸モーター", "D11 / D12", "L298N #2 IN1 / IN2", "디지털 출력 (L298N #2 한 채널만 사용, 나머지 채널 미사용)\nデジタル出力（L298N #2 1chのみ使用、残り1ch未使用）"),
        (11, "솔레노이드 릴레이 / ソレノイドリレー", "D13", "Relay IN", "디지털 출력 (솔레노이드 ON/OFF 제어 / 트리거 논리 실물 확인)\nデジタル出力（ソレノイドON/OFF制御 / トリガー論理確認）"),
        (12, "부저 / ブザー", "A2", "Buzzer", "디지털 출력 (패시브 부저 음향 출력)\nデジタル出力（パッシブブザー音響出力）"),
        (13, "예비 / 予備", "A3", "미사용 / 未使用", "향후 기능 확장용 예비 핀\n今後の拡張用予備ピン"),
        (14, "LCD SDA / LCD SDA", "A4", "I2C SDA", "I2C 데이터 라인 (1602 LCD + I2C 백팩)\nI2Cデータライン（1602 LCD＋I2Cバックパック）"),
        (15, "LCD SCL / LCD SCL", "A5", "I2C SCL", "I2C 클럭 라인 (1602 LCD + I2C 백팩)\nI2Cクロックライン（1602 LCD＋I2Cバックパック）"),
        (16, "USB 시리얼 / USBシリアル", "D0 / D1", "외부 회로 연결하지 않음\n外部回路を接続しない", "USB 스케치 업로드 및 시리얼 모니터 전용으로 비워둠\nUSB書き込みおよびシリアルモニタ用に必ず空けておく"),
    ]

    notes = [
        "1. L298N #1의 두 채널은 각각 X축(D7/D8)과 Y축(D9/D10) 모터에 사용한다. / L298N #1の2チャンネルはそれぞれX軸・Y軸に使用する。",
        "2. L298N #2는 한 채널(D11/D12)만 Z축 모터에 사용하며, 나머지 한 채널은 사용하지 않는다. / L298N #2は1チャンネルのみZ軸モーターに使用し、残り1チャンネルは未使用とする。",
        "3. ENA/ENB는 고정 속도 운전을 전제로 하며, 실제 L298N 모듈의 점퍼(5V 활성화) 및 연결 상태를 반드시 확인한다. / ENA/ENBは固定速度運転を前提とし、実物モジュールのジャンパ・接続状態を確認する。",
        "4. LCD는 1602 문자 LCD에 I2C 백팩을 장착한 구성을 전제로 하며, A4(SDA)·A5(SCL)에 연결한다. / LCDは1602 LCDにI2Cバックパックを装着した構成を前提とする。",
        "5. TCRT5000 센서의 디지털 OUT 신호를 Arduino 디지털 입력(D4~D6)으로 수신한다. / TCRT5000センサーのOUT信号をArduinoデジタル入力（D4〜D6）で受信する。",
        "6. TCRT5000 센서의 감지 시 출력 논리(HIGH/LOW)는 실제 모듈에서 확인한 뒤 코드에 반영해야 한다. / センサー検知時の出力論理（HIGH/LOW）は実物モジュールで確認後にコードへ反映する。",
        "7. D0/D1은 USB 프로그램 업로드 및 시리얼 모니터 디버깅을 위해 외부 회로를 연결하지 않고 비워둔다. / D0/D1はUSBアップロードおよびシリアルモニタのため外部回路を接続しない。",
        "8. [전원 주의] 모터·솔레노이드 전원은 Arduino 5V 핀에서 공급하지 말고 별도 외부 전원을 사용하며, Arduino와 L298N의 GND는 반드시 공통 연결한다. / 【電源注意】モーター電源はArduino 5Vから供給せず、GNDは必ず共通接続する。",
    ]

    rows = []
    merges = ["A1:E1", "A2:E2"]

    rows.append(
        {
            "row_idx": 1,
            "height": 34,
            "cells": [(1, "Arduino Uno R3 핀맵 및 배선 기준 / Arduino Uno R3 ピンマップ・配線基準", 1, False)]
            + [(c, "", 1, False) for c in range(2, 6)],
        }
    )
    rows.append(
        {
            "row_idx": 2,
            "height": 26,
            "cells": [
                (
                    1,
                    "크레인 게임 제어 보드(Arduino Uno R3) 기준 핀 배치표 | クレーンゲーム制御ボード（Arduino Uno R3）基準ピン配置表",
                    2,
                    False,
                )
            ]
            + [(c, "", 2, False) for c in range(2, 6)],
        }
    )
    rows.append({"row_idx": 3, "height": 8, "cells": [(c, "", 0, False) for c in range(1, 6)]})

    headers = [
        "No.",
        "기능 / 機能",
        "Arduino 핀 / ピン",
        "연결 대상 / 接続先",
        "비고 및 확인 사항 / 備考・確認事項",
    ]
    rows.append(
        {
            "row_idx": 4,
            "height": 30,
            "cells": [(i, h, 3, False) for i, h in enumerate(headers, start=1)],
        }
    )

    for idx, (no, func, pin, target, note) in enumerate(pin_rows):
        r_idx = 5 + idx
        zebra = idx % 2 == 1
        s_center_bold = 11 if zebra else 7
        s_left_bold = 10 if zebra else 6
        s_left = 9 if zebra else 5

        # Highlight USB serial (D0/D1) subtly in red tint, spare (A3) in light gray
        if pin == "D0 / D1":
            s_pin = 20
        elif pin == "A3":
            s_pin = 16
        else:
            s_pin = 12

        ht = calc_row_height([str(no), func, pin, target, note], col_widths, min_h=30, line_h=15.0, pad=9)
        rows.append(
            {
                "row_idx": r_idx,
                "height": ht,
                "cells": [
                    (1, no, s_center_bold, True),
                    (2, func, s_left_bold, False),
                    (3, pin, s_pin, False),
                    (4, target, s_left_bold, False),
                    (5, note, s_left, False),
                ],
            }
        )

    # Blank row
    rows.append({"row_idx": 21, "height": 12, "cells": [(c, "", 0, False) for c in range(1, 6)]})

    # Notes section header
    merges.append("A22:E22")
    rows.append(
        {
            "row_idx": 22,
            "height": 26,
            "cells": [(1, "배선 및 핀맵 주의사항 / 配線・ピンマップに関する注意事項", 21, False)]
            + [(c, "", 21, False) for c in range(2, 6)],
        }
    )

    total_width = sum(col_widths)
    for i, n_text in enumerate(notes):
        r_idx = 23 + i
        merges.append(f"A{r_idx}:E{r_idx}")
        ht = calc_row_height([n_text], [total_width - 4], min_h=24, line_h=15.0, pad=8)
        rows.append(
            {
                "row_idx": r_idx,
                "height": ht,
                "cells": [(1, n_text, 22, False)] + [(c, "", 22, False) for c in range(2, 6)],
            }
        )

    return make_sheet_xml(
        ss=ss,
        col_widths=col_widths,
        rows=rows,
        merges=merges,
        freeze_row=4,
        autofilter_ref="A4:E20",
        orientation="landscape",
    )


def build_checklist_sheet(ss: SharedStrings):
    col_widths = [7, 34, 72, 16]

    checks = [
        (
            1,
            "LCD I2C 백팩 호환성·주소·전압 확인\nLCD I2Cバックパックの互換性・アドレス・電圧確認",
            "1602 LCD와 I2C 백팩 모듈의 핀 배열 호환성 및 동작 전압(5V)을 확인한다. "
            "I2C 주소(일반적으로 0x27 또는 0x3F)는 실물에 전원을 인가해 I2C 스캐너로 확인 후 코드에 반영하고, 대비(Contrast) 가변저항을 조정한다.\n"
            "1602 LCDとI2Cバックパックのピン互換性・動作電圧（5V）を確認する。"
            "I2Cアドレス（0x27または0x3Fが一般的）は実物でI2Cスキャナー等により確認し、コントラスト調整も行う。",
            "중간 / 中",
        ),
        (
            2,
            "TCRT5000 센서 출력 극성 및 감도 확인\nTCRT5000センサーの出力極性および感度確認",
            "TCRT5000 모듈의 감지 시 디지털 OUT 논리(HIGH/LOW)는 제품명만으로 단정하지 말고 실물 테스트로 확인 후 코드에 반영한다. "
            "온보드 가변저항으로 문턱 감도를 조정한다.\n"
            "TCRT5000の検知時デジタルOUT論理（HIGH/LOW）は製品名だけで判断せず、実物で確認してからコードに反映する。"
            "モジュール上の可変抵抗で感度しきい値を調整する。",
            "높음 / 高",
        ),
        (
            3,
            "구슬 색상·표면에 따른 센서 검출 성능 확인\n玉の色・表面状態によるセンサー検出性能の確認",
            "적외선 반사율은 구슬의 색상(특히 검은색·어두운색)과 재질·표면 광택에 크게 좌우된다. "
            "실제 게임에 사용할 모든 종류의 구슬로 TCRT5000 검출 테스트를 사전에 수행한다.\n"
            "赤外線反射率は玉の色（特に黒・濃色）や材質・表面光沢に大きく左右される。"
            "実戦で使用する全種類の玉を用いて事前に検出テストを実施する。",
            "높음 / 高",
        ),
        (
            4,
            "센서와 구슬 사이의 설치 거리 조정\nセンサーと玉の間の設置距離調整",
            "제품 페이지 표기 검출거리(1~25mm)는 참고값이다. 실제 구슬이 득점 구멍을 통과할 때 안정적으로 반응하는 최적 설치 거리를 실험으로 찾고, "
            "발광부·수광부의 반사 경로를 브래킷이 가리지 않도록 고정한다.\n"
            "製品ページの表記検出距離（1〜25mm）は参考値。玉が確実に反応する最適距離を実測し、発光・受光の反射経路を塞がない位置に固定する。",
            "높음 / 高",
        ),
        (
            5,
            "센서 주변의 외부광 차단\nセンサー周囲の外乱光遮断",
            "실내 조명이나 태양광의 적외선 성분이 TCRT5000 오동작을 유발할 수 있다. "
            "득점 구멍 주변에 불투명 커버(차광 구조)를 설치하여 외부광 유입을 최소화한다.\n"
            "室内照明や太陽光に含まれる赤外線により誤検知が起きる可能性がある。"
            "得点穴周辺に不透明カバー（遮光構造）を設け、外乱光を遮断する。",
            "중간 / 中",
        ),
        (
            6,
            "중복 득점 방지 로직 확인\n重複得点防止ロジックの確認",
            "구슬 1개가 센서를 통과하거나 멈춰 있는 동안 점수가 여러 번 가산되지 않도록, 에지 검출(상태 변화 감지) 및 디바운스/쿨다운 시간 로직을 코드에 구현하고 실물로 검증한다.\n"
            "玉1個の通過・滞留中にスコアが多重加算されないよう、エッジ検出およびデバウンス／クールダウン処理を実装し実機で検証する。",
            "중간 / 中",
        ),
        (
            7,
            "L298N 모터 전류 허용 범위 및 발열 확인\nL298Nのモーター電流許容範囲および発熱確認",
            "연결할 DC 기어드 모터의 정격전류와 기동전류가 L298N의 채널당 허용 전류 범위 내인지 확인한다. "
            "또한 L298N 특유의 내부 전압 강하(약 1.4~2V 이상)와 연속 구동 시 방열판 발열을 실측 점검한다.\n"
            "接続するモーターの定格電流・起動電流がL298Nの許容範囲内か確認する。"
            "またL298N特有の電圧降下と連続運転時のヒートシンク発熱を実測確認する。",
            "높음 / 高",
        ),
        (
            8,
            "모터 정격전압과 기동전류(스톨 전류) 확인\nモーターの定格電圧と起動電流（ストール電流）確認",
            "X/Y/Z축 DC 기어드 모터 3개의 정격전압, 정격전류, 기동전류(스톨 전류), 감속비를 데이터시트 또는 실측으로 확인한다. "
            "이를 기준으로 모터용 외부 DC 전원의 전압·전류 용량을 여유 있게 선정한다.\n"
            "X/Y/Z軸モーターの定格電圧・定格電流・起動電流（ストール電流）・減速比を確認し、モーター用外部DC電源の容量を余裕を持って選定する。",
            "높음 / 高",
        ),
        (
            9,
            "Arduino와 모터 드라이버의 GND 공통 연결\nArduinoとモータードライバーのGND共通接続",
            "Arduino Uno R3와 L298N 모듈(#1, #2) 및 외부 모터 전원의 GND를 반드시 공통(Common GND)으로 연결한다. "
            "GND가 분리되어 있으면 제어 신호(IN1~IN4) 기준 전위가 불안정해 오동작한다.\n"
            "Arduino Uno R3とL298N（#1・#2）および外部電源のGNDを必ず共通接続する。"
            "GNDが分離していると制御信号の基準電位が定まらず誤動作の原因となる。",
            "높음 / 高",
        ),
        (
            10,
            "Arduino 5V 핀에서 모터 전원 공급 금지\nArduino 5Vピンからのモーター電源供給禁止",
            "DC 모터나 솔레노이드의 구동 전원을 Arduino 5V 핀에서 직접 공급하지 않는다. "
            "과전류로 인한 전압 강하, Arduino 리셋, 내부 레귤레이터 파손을 방지하기 위해 반드시 별도 외부 DC 전원을 사용한다.\n"
            "モーターやソレノイドの駆動電源をArduinoの5Vピンから供給してはならない。"
            "過電流によるリセットや基板破損を防ぐため、必ず外部DC電源を使用する。",
            "높음 / 高",
        ),
        (
            11,
            "솔레노이드 정격전압과 소비전류 확인\nソレノイドの定格電圧と消費電流確認",
            "선정할 솔레노이드의 정격전압, 소비전류, 흡인력을 데이터시트 또는 실물로 확인한다. "
            "전원 용량, 릴레이 접점 정격, 플라이백 다이오드 사양을 모두 솔레노이드 실물 스펙에 맞춰 결정한다.\n"
            "使用するソレノイドの定格電圧・消費電流・吸引力を確認し、専用電源・リレー接点定格・フライバックダイオードの仕様を整合させる。",
            "높음 / 高",
        ),
        (
            12,
            "솔레노이드 연속 통전 가능 여부 및 발열 확인\nソレノイドの連続通電可否および発熱確認",
            "본 게임은 GRAB 상태에서 솔레노이드를 계속 ON으로 유지하는 방식이다. "
            "반드시 연속 통전(100% Duty) 대응 제품인지 확인하고, 순간 통전 전용품이라면 과열·화재·소손 위험이 있으므로 사용하지 않거나 통전 시간 제한·방열 대책을 마련한다.\n"
            "GRAB状態で通電を維持する制御のため、連続通電（100%ED）対応品か必ず確認する。"
            "間欠通電専用品は過熱・焼損の危険があるため注意し、発熱テストを実施する。",
            "높음 / 高",
        ),
        (
            13,
            "릴레이 접점의 DC 전압 및 전류 정격 확인\nリレー接点のDC電圧および電流定格確認",
            "릴레이 모듈에 표기된 정격 중 AC 정격이 아닌 **DC 전압 및 유도성 부하(솔레노이드) 전류 정격**이 충분한지 확인한다. "
            "DC 유도성 부하는 차단 시 아크가 발생하기 쉬우므로 정격 여유를 확보한다.\n"
            "リレー表記のAC定格ではなく、DC電圧および誘導性負荷（ソレノイド）に対する電流定格が十分か確認する。"
            "DC誘導負荷はアークが発生しやすいため余裕を持たせる。",
            "높음 / 高",
        ),
        (
            14,
            "솔레노이드 코일의 역기전력 보호\nソレノイドコイルの逆起電力保護",
            "DC 솔레노이드 OFF 시 발생하는 높은 역기전력(서지)으로 인한 릴레이 접점 손상 및 Arduino 오동작을 막기 위해, "
            "솔레노이드 코일 양단에 플라이백 다이오드를 역병렬로 설치한다. 다이오드 정격과 극성(캐소드→+, 애노드→-)을 반드시 확인한다.\n"
            "ソレノイド遮断時の逆起電力（サージ）による接点損傷やArduino誤動作を防ぐため、コイル両端にフライバックダイオードを逆並列接続し、定格と極性を確認する。",
            "높음 / 高",
        ),
        (
            15,
            "리미트 스위치 미사용(시간 기반 제어)의 기계적 한계·스토퍼 확인\nリミットスイッチ未使用（時間制御）の機械的限界とストッパー確認",
            "리미트 스위치를 사용하지 않는 시간 기반 제어에서는 모터 속도 편차나 조작 누적에 의해 X/Y/Z축이 끝단에 충돌(오버런)할 수 있다. "
            "기계적 스토퍼의 강도와 충격 흡수 구조, 끝단 구속 시 모터 스톨 전류 및 기어 파손 위험을 사전에 확인하고 안전 동작 시간을 설정한다.\n"
            "リミットスイッチを用いない時間制御では端面への衝突（オーバーラン）が起こり得る。"
            "機械的ストッパーの強度・緩衝構造、拘束時のストール電流やギア破損リスクを確認し、安全な駆動時間を設定する。",
            "높음 / 高",
        ),
    ]

    rows = []
    merges = ["A1:D1", "A2:D2"]

    rows.append(
        {
            "row_idx": 1,
            "height": 34,
            "cells": [(1, "실제 제작 전 필수 확인사항 체크리스트 / 実機製作前の必須確認事項チェックリスト", 1, False)]
            + [(c, "", 1, False) for c in range(2, 5)],
        }
    )
    rows.append(
        {
            "row_idx": 2,
            "height": 26,
            "cells": [
                (
                    1,
                    "부품 구매·배선·조립 전 반드시 검증해야 할 전기적·기계적 체크리스트 (총 15항목) | 購入・配線・組立前に必ず確認すべき電気的・機械的チェック項目（全15項目）",
                    2,
                    False,
                )
            ]
            + [(c, "", 2, False) for c in range(2, 5)],
        }
    )
    rows.append({"row_idx": 3, "height": 8, "cells": [(c, "", 0, False) for c in range(1, 5)]})

    headers = [
        "No.",
        "항목 / 項目",
        "확인 내용 / 確認内容",
        "중요도 / 重要度",
    ]
    rows.append(
        {
            "row_idx": 4,
            "height": 30,
            "cells": [(i, h, 3, False) for i, h in enumerate(headers, start=1)],
        }
    )

    for idx, (no, title, content, imp) in enumerate(checks):
        r_idx = 5 + idx
        zebra = idx % 2 == 1
        s_center_bold = 11 if zebra else 7
        s_left_bold = 10 if zebra else 6
        s_left = 9 if zebra else 5
        s_imp = 20 if "높음" in imp else 18

        ht = calc_row_height([str(no), title, content, imp], col_widths, min_h=40, line_h=15.0, pad=10)
        rows.append(
            {
                "row_idx": r_idx,
                "height": ht,
                "cells": [
                    (1, no, s_center_bold, True),
                    (2, title, s_left_bold, False),
                    (3, content, s_left, False),
                    (4, imp, s_imp, False),
                ],
            }
        )

    rows.append({"row_idx": 20, "height": 10, "cells": [(c, "", 0, False) for c in range(1, 5)]})
    merges.append("A21:D21")
    rows.append(
        {
            "row_idx": 21,
            "height": 26,
            "cells": [
                (
                    1,
                    "중요도 요약: 높음 / 高 12건, 중간 / 中 3건 — 특히 전원 분리·GND 공통·L298N 발열·솔레노이드 연속 통전 안전성은 전원 인가 전 필수 점검",
                    24,
                    False,
                )
            ]
            + [(c, "", 24, False) for c in range(2, 5)],
        }
    )

    return make_sheet_xml(
        ss=ss,
        col_widths=col_widths,
        rows=rows,
        merges=merges,
        freeze_row=4,
        autofilter_ref="A4:D19",
        orientation="landscape",
    )


def build_jp_submission_sheet(ss: SharedStrings):
    """Instructor submission sheet: Japanese only, simplified (No., 分類, 部品名, 数量, 用途)."""
    col_widths = [6, 13, 34, 18, 42]

    cat_style = {
        "制御": 12,
        "表示": 12,
        "入力": 13,
        "センサー": 13,
        "出力": 14,
        "駆動": 14,
        "電源": 15,
        "保護": 15,
        "機構": 16,
    }

    items = [
        (1, "制御", "Arduino Uno R3", 1, "メイン制御ボード（入出力・駆動・表示の統合制御）"),
        (2, "表示", "1602 キャラクタLCD", 1, "残り時間・スコア・ゲーム状態の表示"),
        (3, "表示", "LCD用 I2Cシリアルインタフェースモジュール（KKHMF / PCF8574T）", 1, "1602 LCD背面装着用 I2C通信変換（HW-61受領済・5V・0x27）"),
        (4, "入力", "アナログジョイスティックモジュール", 1, "クレーン X軸・Y軸の移動操作"),
        (5, "入力", "プッシュボタン", 2, "ゲーム開始（START）および把持・解放（GRAB/RELEASE）"),
        (6, "センサー", "TCRT5000 反射型赤外線センサーモジュール", 3, "各得点穴（3箇所）における玉の通過・到達検知"),
        (7, "出力", "パッシブブザー", 1, "得点およびゲーム状態の通知音出力"),
        (8, "出力", "リレーモジュール", 1, "ソレノイド電源のON/OFFスイッチング制御"),
        (9, "駆動", "L298N モータードライバーモジュール", 2, "X・Y軸（#1）およびZ軸（#2）DCモーターの正逆駆動"),
        (10, "駆動", "DCギヤードモーター", 3, "X軸・Y軸・Z軸の駆動（各軸1個）"),
        (11, "駆動", "プッシュソレノイド（タカハ機工 CBS12400320）", 1, "玉の把持・解放（DC12V・0.375A・32Ω・100%連続通電対応）"),
        (12, "電源", "モーター用外部DC電源", 1, "DCギヤードモーターおよびL298N駆動用電源"),
        (13, "電源", "ソレノイド用DC電源", 1, "リレー接点経由でのソレノイド駆動用電源（DC12V・1A以上推奨）"),
        (14, "保護", "DCソレノイド用フライバックダイオード", 1, "ソレノイド遮断時の逆起電力抑制（必須・逆並列接続）"),
        (15, "機構", "センサー固定ブラケット（遮光カバーなし）", "3セット", "得点穴（素穴）へのTCRT5000センサー固定"),
        (16, "機構", "モーター・ドライバー固定部品", "適量（設計後に決定）", "ボルト・ナット・スペーサー・ブラケット等の固定金具"),
    ]

    rows = []
    merges = ["A1:E1", "A2:E2"]

    rows.append(
        {
            "row_idx": 1,
            "height": 34,
            "cells": [(1, "Arduino クレーンゲーム 部品表（提出用）", 1, False)]
            + [(c, "", 1, False) for c in range(2, 6)],
        }
    )
    rows.append(
        {
            "row_idx": 2,
            "height": 24,
            "cells": [
                (
                    1,
                    "制御ボード：Arduino Uno R3 ／ 駆動方式：DCギヤードモーター3軸（X・Y・Z）＋ソレノイド把持方式",
                    2,
                    False,
                )
            ]
            + [(c, "", 2, False) for c in range(2, 6)],
        }
    )
    rows.append({"row_idx": 3, "height": 8, "cells": [(c, "", 0, False) for c in range(1, 6)]})

    headers = ["No.", "分類", "部品名", "数量", "用途"]
    rows.append(
        {
            "row_idx": 4,
            "height": 28,
            "cells": [(i, h, 3, False) for i, h in enumerate(headers, start=1)],
        }
    )

    for idx, (no, cat, name_jp, qty, usage) in enumerate(items):
        r_idx = 5 + idx
        zebra = idx % 2 == 1
        s_center_bold = 11 if zebra else 7
        s_left_bold = 10 if zebra else 6
        s_left = 9 if zebra else 5
        s_cat = cat_style[cat]
        is_qty_num = isinstance(qty, int)

        ht = calc_row_height([str(no), cat, name_jp, str(qty), usage], col_widths, min_h=26, line_h=15.0, pad=8)
        rows.append(
            {
                "row_idx": r_idx,
                "height": ht,
                "cells": [
                    (1, no, s_center_bold, True),
                    (2, cat, s_cat, False),
                    (3, name_jp, s_left_bold, False),
                    (4, qty, s_center_bold, is_qty_num),
                    (5, usage, s_left, False),
                ],
            }
        )

    rows.append({"row_idx": 21, "height": 8, "cells": [(c, "", 0, False) for c in range(1, 6)]})
    merges.append("A22:E22")
    rows.append(
        {
            "row_idx": 22,
            "height": 24,
            "cells": [
                (
                    1,
                    "※ 計16品目。シミュレーション検証用部品（試験用LED・抵抗・ブレッドボード・ジャンパワイヤ・一般配線材等）は除外しています。",
                    23,
                    False,
                )
            ]
            + [(c, "", 23, False) for c in range(2, 6)],
        }
    )

    return make_sheet_xml(
        ss=ss,
        col_widths=col_widths,
        rows=rows,
        merges=merges,
        freeze_row=4,
        autofilter_ref="A4:E20",
        orientation="portrait",
        fit_to_height=1,
    )


def create_workbook(output_path: str):
    ss = SharedStrings()
    sheet1_xml = build_bom_sheet(ss)
    sheet2_xml = build_jp_submission_sheet(ss)
    styles_xml = build_styles_xml()
    sst_xml = ss.to_xml()

    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>'
        "</Types>"
    )

    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )

    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<bookViews><workbookView activeTab="0"/></bookViews>'
        "<sheets>"
        '<sheet name="부품 리스트_BOM" sheetId="1" r:id="rId1"/>'
        '<sheet name="部品表_提出用" sheetId="2" r:id="rId2"/>'
        "</sheets>"
        "<definedNames>"
        '<definedName name="_xlnm.Print_Titles" localSheetId="0">\'부품 리스트_BOM\'!$1:$4</definedName>'
        '<definedName name="_xlnm.Print_Titles" localSheetId="1">\'部品表_提出用\'!$1:$4</definedName>'
        "</definedNames>"
        "</workbook>"
    )

    workbook_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>'
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        '<Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>'
        "</Relationships>"
    )

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types.encode("utf-8"))
        zf.writestr("_rels/.rels", root_rels.encode("utf-8"))
        zf.writestr("xl/workbook.xml", workbook_xml.encode("utf-8"))
        zf.writestr("xl/_rels/workbook.xml.rels", workbook_rels.encode("utf-8"))
        zf.writestr("xl/styles.xml", styles_xml.encode("utf-8"))
        zf.writestr("xl/sharedStrings.xml", sst_xml.encode("utf-8"))
        zf.writestr("xl/worksheets/sheet1.xml", sheet1_xml.encode("utf-8"))
        zf.writestr("xl/worksheets/sheet2.xml", sheet2_xml.encode("utf-8"))

    print(f"Successfully generated: {output_path} ({os.path.getsize(output_path)} bytes)")


def create_jp_submission_workbook(output_path: str):
    ss = SharedStrings()
    sheet1_xml = build_jp_submission_sheet(ss).replace('tabSelected="0"', 'tabSelected="1"', 1)
    styles_xml = build_styles_xml()
    sst_xml = ss.to_xml()

    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>'
        "</Types>"
    )

    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )

    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<bookViews><workbookView activeTab="0"/></bookViews>'
        "<sheets>"
        '<sheet name="部品表_提出用" sheetId="1" r:id="rId1"/>'
        "</sheets>"
        "<definedNames>"
        '<definedName name="_xlnm.Print_Titles" localSheetId="0">\'部品表_提出用\'!$1:$4</definedName>'
        "</definedNames>"
        "</workbook>"
    )

    workbook_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>'
        "</Relationships>"
    )

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types.encode("utf-8"))
        zf.writestr("_rels/.rels", root_rels.encode("utf-8"))
        zf.writestr("xl/workbook.xml", workbook_xml.encode("utf-8"))
        zf.writestr("xl/_rels/workbook.xml.rels", workbook_rels.encode("utf-8"))
        zf.writestr("xl/styles.xml", styles_xml.encode("utf-8"))
        zf.writestr("xl/sharedStrings.xml", sst_xml.encode("utf-8"))
        zf.writestr("xl/worksheets/sheet1.xml", sheet1_xml.encode("utf-8"))

    print(f"Successfully generated: {output_path} ({os.path.getsize(output_path)} bytes)")


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    out_jp = os.path.join(base_dir, "Crane_Game_Arduino_BOM_JP_Submission.xlsx")
    create_jp_submission_workbook(out_jp)

    out_kr_jp = os.path.join(base_dir, "Crane_Game_Arduino_BOM_KR_JP.xlsx")
    ss = SharedStrings()
    sheet1_xml = build_bom_sheet(ss)
    styles_xml = build_styles_xml()
    sst_xml = ss.to_xml()
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>'
        "</Types>"
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )
    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<bookViews><workbookView activeTab="0"/></bookViews>'
        "<sheets>"
        '<sheet name="부품 리스트_BOM" sheetId="1" r:id="rId1"/>'
        "</sheets>"
        "<definedNames>"
        '<definedName name="_xlnm.Print_Titles" localSheetId="0">\'부품 리스트_BOM\'!$1:$4</definedName>'
        "</definedNames>"
        "</workbook>"
    )
    workbook_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>'
        "</Relationships>"
    )
    for target in (out_kr_jp, out_kr_jp.replace(".xlsx", "_v2.xlsx")):
        try:
            with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("[Content_Types].xml", content_types.encode("utf-8"))
                zf.writestr("_rels/.rels", root_rels.encode("utf-8"))
                zf.writestr("xl/workbook.xml", workbook_xml.encode("utf-8"))
                zf.writestr("xl/_rels/workbook.xml.rels", workbook_rels.encode("utf-8"))
                zf.writestr("xl/styles.xml", styles_xml.encode("utf-8"))
                zf.writestr("xl/sharedStrings.xml", sst_xml.encode("utf-8"))
                zf.writestr("xl/worksheets/sheet1.xml", sheet1_xml.encode("utf-8"))
            print(f"Successfully updated: {target} ({os.path.getsize(target)} bytes)")
            break
        except PermissionError:
            print(f"LOCKED: {target}")
