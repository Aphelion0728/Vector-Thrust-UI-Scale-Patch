# -*- coding: utf-8 -*-
"""VectorThrust UI 720p 逻辑缩放补丁 —— 核心打补丁模块。

原理
----
1. 在可执行文件末尾新增 PE 节 ``.vtui``，写入所有桩代码与全局变量；
2. 挂钩 MyGUI 视口尺寸设置处，把 UI 逻辑高度固定为 720（宽度按物理宽高比换算）；
3. 游戏内部若干处把物理鼠标坐标直接用于自绘 UI 命中判定/布局的地方，改为
   调用统一的 ``scale_xy`` 换算成逻辑坐标；
4. HUD 的世界→屏幕投影原先使用物理视口尺寸，改为使用逻辑尺寸。

补丁针对特定的 VectorThrust.exe 版本（见 ``ORIGINAL_SHA256``），
其他版本会因字节校验失败而拒绝打补丁。
"""

from __future__ import annotations

import hashlib
import struct

import pefile
from keystone import Ks, KS_ARCH_X86, KS_MODE_32

# 原版（Steam 版）VectorThrust.exe 的 SHA256
ORIGINAL_SHA256 = (
    "cf109d14a793ca8dbe34b8a10d29e1da6152d7f97ad24d8d2d7612efea676e48"
)
# 补丁后（v11）的 SHA256，仅用于自检
PATCHED_SHA256 = (
    "9628f506dfd555096185d4db79b0977c3f246ac95f5f65f523ed48d8fb60edd1"
)
SECTION_NAME = b".vtui\x00\x00\x00"

# ---- 补丁点位 -------------------------------------------------------------
SITE_VIEW = 0x00C9A909
SITE_MOVE = 0x00BBDB57
SITE_PRESS = 0x00BBDB7D
SITE_RELEASE = 0x00BBDBA4
SITE_MENU_MOUSE = 0x005BDDE0
MENU_MOUSE_NEXT = 0x005BDDEF
SITE_SUB_A = 0x00B8D502
SUB_A_NEXT = 0x00B8D511
SITE_SUB_B = 0x00B8D7B9
SUB_B_NEXT = 0x00B8D7C8
SITE_BS = 0x00C0CC5C
BS_NEXT = 0x00C0CC71
BS_LEN = 21
SITE_IM = 0x00B37ED3
IM_NEXT = 0x00B37EE8
IM_LEN = 21
SITE_SK = 0x00C228FD
SK_NEXT = 0x00C2291B
SK_LEN = 30
SITE_CH = 0x00C77D18
CH_NEXT = 0x00C77D31
CH_LEN = 25
SITE_OPT = 0x00BBE498
OPT_NEXT = 0x00BBE4B0
OPT_LEN = 24
SITE_PAUSE = 0x008B13DB
PAUSE_NEXT = 0x008B13EE
PAUSE_LEN = 19
SITE_HANGAR = 0x00B7D68F
HANGAR_NEXT = 0x00B7D6A1
HANGAR_LEN = 18
SITE_SHARE = 0x00B38848
SHARE_NEXT = 0x00B38863
SHARE_LEN = 27
SITE_PREV = 0x00B65A30
PREV_NEXT = 0x00B65A4A
PREV_LEN = 26

# HUD 投影：getActualWidth/Height 调用点
HUD_SITES = (
    0x00586473, 0x0058648B,
    0x004BF29E, 0x004BF2B3,
    0x00518DE0, 0x00518DF5,
    0x006DD023, 0x006DD03B,
    0x006E4673, 0x006E468B,
    0x0051578E, 0x005157A3,
)

EXPECT = {
    SITE_MENU_MOUSE: bytes.fromhex("8986b8000000" "8b4d4c" "898ebc000000"),
    SITE_SUB_A: bytes.fromhex("8987b8000000" "8b4b4c" "898fbc000000"),
    SITE_SUB_B: bytes.fromhex("8986b8000000" "8b4f4c" "898ebc000000"),
    SITE_BS: bytes.fromhex("8986a4000000" "8b4b4c" "8b868c000000" "898ea8000000"),
    SITE_IM: bytes.fromhex("8b473c" "8b750c" "8983a4000000" "8b4f4c" "898ba8000000"),
    SITE_SK: bytes.fromhex("8b483c" "d80da077e300" "898fb0000000" "8b504c"
                           "8b8fa4000000" "8997b4000000"),
    SITE_CH: bytes.fromhex("8b463c" "8987b0020000" "a1880cf700" "85c0"
                           "8b4e4c" "898fb4020000"),
    SITE_OPT: bytes.fromhex("8b473c" "d94508" "d80da077e300" "894664"
                            "8b4f4c" "8b4644" "894e68"),
    SITE_PAUSE: bytes.fromhex("8b473c" "d8442414" "894658" "8b4f4c" "d95e7c" "894e5c"),
    SITE_HANGAR: bytes.fromhex("8b513c" "899790010000" "8b414c" "898794010000"),
    SITE_SHARE: bytes.fromhex("8b483c" "d94508" "d80da077e300" "894e7c"
                              "8b504c" "8b4e48" "899680000000"),
    SITE_PREV: bytes.fromhex("8b483c" "d80da877e300" "53" "894e7c"
                             "8b504c" "8b4e40" "57" "899680000000"),
}
EXPECT.update({
    0x00586473: bytes.fromhex("ff15a4aedf00"),
    0x0058648B: bytes.fromhex("ff15a8aedf00"),
    0x004BF29E: bytes.fromhex("ff15a4aedf00"),
    0x004BF2B3: bytes.fromhex("ff15a8aedf00"),
    0x00518DE0: bytes.fromhex("ff15a4aedf00"),
    0x00518DF5: bytes.fromhex("ff15a8aedf00"),
    0x006DD023: bytes.fromhex("ff15a4aedf00"),
    0x006DD03B: bytes.fromhex("ff15a8aedf00"),
    0x006E4673: bytes.fromhex("ff15a4aedf00"),
    0x006E468B: bytes.fromhex("ff15a8aedf00"),
    0x0051578E: bytes.fromhex("ff15a4aedf00"),
    0x005157A3: bytes.fromhex("ff15a8aedf00"),
})


class PatchError(RuntimeError):
    """补丁过程中的可预期错误。"""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def has_vtui_section(data: bytes) -> bool:
    try:
        pe = pefile.PE(data=data, fast_load=True)
    except pefile.PEFormatError:
        return False
    return any(s.Name.rstrip(b"\x00") == b".vtui" for s in pe.sections)


def inspect(data: bytes) -> dict:
    """识别输入文件状态。"""
    if not data[:2] == b"MZ":
        return {"status": "invalid", "sha256": sha256(data), "size": len(data)}
    digest = sha256(data)
    if digest == ORIGINAL_SHA256:
        status = "original"
    elif digest == PATCHED_SHA256 or has_vtui_section(data):
        status = "patched"
    else:
        status = "unknown"
    return {"status": status, "sha256": digest, "size": len(data)}


def _asm(ks, src: str, addr: int) -> bytes:
    enc, _ = ks.asm(src, addr)
    if enc is None:
        raise PatchError("内置汇编编码失败（不应发生）：" + src.strip().splitlines()[0])
    return bytes(enc)


def _build(data: bytes) -> bytes:
    pe = pefile.PE(data=data)
    if pe.OPTIONAL_HEADER.Magic != 0x10B:
        raise PatchError("仅支持 32 位 PE。")
    image_base = pe.OPTIONAL_HEADER.ImageBase

    def va2off(va: int) -> int:
        rva = va - image_base
        for s in pe.sections:
            if s.VirtualAddress <= rva < s.VirtualAddress + max(
                s.Misc_VirtualSize, s.SizeOfRawData
            ):
                return s.PointerToRawData + (rva - s.VirtualAddress)
        raise PatchError("VA 不在任何节内：0x%08X" % va)

    # 1) 校验所有目标点位的原始字节
    for va, exp in EXPECT.items():
        off = va2off(va)
        got = data[off:off + len(exp)]
        if got != exp:
            raise PatchError(
                "点位 0x%08X 字节不匹配（游戏版本可能不同）：期望 %s，实际 %s"
                % (va, exp.hex(), got.hex())
            )

    last = pe.sections[-1]
    sec_va = (last.VirtualAddress + last.Misc_VirtualSize + 0xFFF) & ~0xFFF
    sec_raw = (last.PointerToRawData + last.SizeOfRawData + 0x1FF) & ~0x1FF
    sec_va_abs = image_base + sec_va

    g_physw = sec_va_abs + 0x00
    g_physh = sec_va_abs + 0x04
    g_logw = sec_va_abs + 0x08
    g_logh = sec_va_abs + 0x0C

    ks = Ks(KS_ARCH_X86, KS_MODE_32)
    blob = bytearray(b"\x00" * 0x10)

    def pad() -> None:
        while len(blob) % 16:
            blob.append(0x90)

    # ---- 通用坐标缩放子程序：eax=x_phys, ecx=y_phys -> eax=x_log, ecx=y_log
    scale_xy_va = sec_va_abs + len(blob)
    blob += _asm(ks, f"""
        push edx
        push ecx
        mov ecx, dword ptr [0x{g_logw:x}]
        test ecx, ecx
        jz sx_done
        mov edx, dword ptr [0x{g_physw:x}]
        test edx, edx
        jz sx_done
        imul eax, ecx
        mov ecx, edx
        shr ecx, 1
        add eax, ecx
        xor edx, edx
        div dword ptr [0x{g_physw:x}]
    sx_done:
        pop ecx
        push eax
        mov edx, dword ptr [0x{g_logh:x}]
        test edx, edx
        jz sy_done
        mov eax, dword ptr [0x{g_physh:x}]
        test eax, eax
        jz sy_done
        imul ecx, edx
        shr eax, 1
        add ecx, eax
        xor edx, edx
        mov eax, ecx
        div dword ptr [0x{g_physh:x}]
        mov ecx, eax
    sy_done:
        pop eax
        pop edx
        ret
    """, scale_xy_va)
    pad()

    menu_stub_va = sec_va_abs + len(blob)
    blob += _asm(ks, f"""
        mov ecx, dword ptr [ebp + 0x4c]
        call 0x{scale_xy_va:x}
        mov dword ptr [esi + 0xb8], eax
        mov dword ptr [esi + 0xbc], ecx
        jmp 0x{MENU_MOUSE_NEXT:x}
    """, menu_stub_va)
    pad()

    sub_a_va = sec_va_abs + len(blob)
    blob += _asm(ks, f"""
        mov ecx, dword ptr [ebx + 0x4c]
        call 0x{scale_xy_va:x}
        mov dword ptr [edi + 0xb8], eax
        mov dword ptr [edi + 0xbc], ecx
        jmp 0x{SUB_A_NEXT:x}
    """, sub_a_va)
    pad()

    sub_b_va = sec_va_abs + len(blob)
    blob += _asm(ks, f"""
        mov ecx, dword ptr [edi + 0x4c]
        call 0x{scale_xy_va:x}
        mov dword ptr [esi + 0xb8], eax
        mov dword ptr [esi + 0xbc], ecx
        jmp 0x{SUB_B_NEXT:x}
    """, sub_b_va)
    pad()

    bs_stub_va = sec_va_abs + len(blob)
    blob += _asm(ks, f"""
        mov ecx, dword ptr [ebx + 0x4c]
        call 0x{scale_xy_va:x}
        mov dword ptr [esi + 0xa4], eax
        mov dword ptr [esi + 0xa8], ecx
        mov eax, dword ptr [esi + 0x8c]
        jmp 0x{BS_NEXT:x}
    """, bs_stub_va)
    pad()

    im_stub_va = sec_va_abs + len(blob)
    blob += _asm(ks, f"""
        mov eax, dword ptr [edi + 0x3c]
        mov ecx, dword ptr [edi + 0x4c]
        call 0x{scale_xy_va:x}
        mov dword ptr [ebx + 0xa4], eax
        mov dword ptr [ebx + 0xa8], ecx
        mov esi, dword ptr [ebp + 0xc]
        jmp 0x{IM_NEXT:x}
    """, im_stub_va)
    pad()

    sk_stub_va = sec_va_abs + len(blob)
    blob += _asm(ks, f"""
        fmul dword ptr [0xe377a0]
        mov edx, dword ptr [eax + 0x3c]
        mov ecx, dword ptr [eax + 0x4c]
        mov eax, edx
        call 0x{scale_xy_va:x}
        mov dword ptr [edi + 0xb0], eax
        mov dword ptr [edi + 0xb4], ecx
        mov ecx, dword ptr [edi + 0xa4]
        jmp 0x{SK_NEXT:x}
    """, sk_stub_va)
    pad()

    ch_stub_va = sec_va_abs + len(blob)
    blob += _asm(ks, f"""
        mov eax, dword ptr [esi + 0x3c]
        mov ecx, dword ptr [esi + 0x4c]
        call 0x{scale_xy_va:x}
        mov dword ptr [edi + 0x2b0], eax
        mov dword ptr [edi + 0x2b4], ecx
        mov eax, dword ptr [0xf70c88]
        test eax, eax
        jmp 0x{CH_NEXT:x}
    """, ch_stub_va)
    pad()

    opt_stub_va = sec_va_abs + len(blob)
    blob += _asm(ks, f"""
        mov eax, dword ptr [edi + 0x3c]
        mov ecx, dword ptr [edi + 0x4c]
        call 0x{scale_xy_va:x}
        mov dword ptr [esi + 0x64], eax
        mov dword ptr [esi + 0x68], ecx
        fld dword ptr [ebp + 8]
        fmul dword ptr [0xe377a0]
        mov eax, dword ptr [esi + 0x44]
        jmp 0x{OPT_NEXT:x}
    """, opt_stub_va)
    pad()

    pause_stub_va = sec_va_abs + len(blob)
    blob += _asm(ks, f"""
        fadd dword ptr [esp + 0x14]
        mov eax, dword ptr [edi + 0x3c]
        mov ecx, dword ptr [edi + 0x4c]
        pushfd
        call 0x{scale_xy_va:x}
        popfd
        mov dword ptr [esi + 0x58], eax
        mov dword ptr [esi + 0x5c], ecx
        fstp dword ptr [esi + 0x7c]
        jmp 0x{PAUSE_NEXT:x}
    """, pause_stub_va)
    pad()

    hangar_stub_va = sec_va_abs + len(blob)
    blob += _asm(ks, f"""
        pushfd
        mov edx, ecx
        mov eax, dword ptr [edx + 0x3c]
        mov ecx, dword ptr [edx + 0x4c]
        call 0x{scale_xy_va:x}
        mov dword ptr [edi + 0x190], eax
        mov dword ptr [edi + 0x194], ecx
        popfd
        jmp 0x{HANGAR_NEXT:x}
    """, hangar_stub_va)
    pad()

    share_stub_va = sec_va_abs + len(blob)
    blob += _asm(ks, f"""
        fld dword ptr [ebp + 8]
        fmul dword ptr [0xe377a0]
        mov edx, eax
        mov eax, dword ptr [edx + 0x3c]
        mov ecx, dword ptr [edx + 0x4c]
        call 0x{scale_xy_va:x}
        mov dword ptr [esi + 0x7c], eax
        mov dword ptr [esi + 0x80], ecx
        mov ecx, dword ptr [esi + 0x48]
        jmp 0x{SHARE_NEXT:x}
    """, share_stub_va)
    pad()

    prev_stub_va = sec_va_abs + len(blob)
    blob += _asm(ks, f"""
        fld dword ptr [esp + 0x50]
        fmul dword ptr [0xe377a8]
        push ebx
        push edi
        mov edx, eax
        mov eax, dword ptr [edx + 0x3c]
        mov ecx, dword ptr [edx + 0x4c]
        call 0x{scale_xy_va:x}
        mov dword ptr [esi + 0x7c], eax
        mov dword ptr [esi + 0x80], ecx
        mov ecx, dword ptr [esi + 0x40]
        jmp 0x{PREV_NEXT:x}
    """, prev_stub_va)
    pad()

    get_w_stub_va = sec_va_abs + len(blob)
    blob += _asm(ks, f"""
        mov eax, dword ptr [0x{g_logw:x}]
        test eax, eax
        jnz done
        mov eax, 1280
    done:
        ret
    """, get_w_stub_va)
    pad()

    get_h_stub_va = sec_va_abs + len(blob)
    blob += _asm(ks, f"""
        mov eax, dword ptr [0x{g_logh:x}]
        test eax, eax
        jnz done
        mov eax, 720
    done:
        ret
    """, get_h_stub_va)
    pad()

    def mouse_stub(iat_va: int, stub_va: int) -> bytes:
        return _asm(ks, f"""
            mov eax, dword ptr [0x{g_logw:x}]
            test eax, eax
            jz pass
            mov edx, dword ptr [0x{g_physw:x}]
            test edx, edx
            jz pass
            push ebx
            push esi
            mov ebx, dword ptr [esp + 0x0c]
            imul ebx, eax
            mov esi, edx
            shr esi, 1
            add ebx, esi
            xor edx, edx
            mov eax, ebx
            div dword ptr [0x{g_physw:x}]
            mov dword ptr [esp + 0x0c], eax
            mov eax, dword ptr [0x{g_logh:x}]
            mov ebx, dword ptr [esp + 0x10]
            imul ebx, eax
            mov esi, dword ptr [0x{g_physh:x}]
            shr esi, 1
            add ebx, esi
            xor edx, edx
            mov eax, ebx
            div dword ptr [0x{g_physh:x}]
            mov dword ptr [esp + 0x10], eax
            pop esi
            pop ebx
        pass:
            jmp dword ptr [0x{iat_va:x}]
        """, stub_va)

    stub_move_va = sec_va_abs + len(blob)
    blob += mouse_stub(0x00DFA4F8, stub_move_va)
    pad()
    stub_press_va = sec_va_abs + len(blob)
    blob += mouse_stub(0x00DFA4FC, stub_press_va)
    pad()
    stub_release_va = sec_va_abs + len(blob)
    blob += mouse_stub(0x00DFA500, stub_release_va)
    pad()

    hook_va = sec_va_abs + len(blob)
    blob += _asm(ks, f"""
        pushad
        mov dword ptr [0x{g_physw:x}], eax
        mov dword ptr [0x{g_physh:x}], ebp
        cmp ebp, 720
        jae scaled
        mov dword ptr [0x{g_logw:x}], eax
        mov dword ptr [0x{g_logh:x}], ebp
        jmp writeback
    scaled:
        mov dword ptr [0x{g_logh:x}], 720
        mov ecx, dword ptr [0x{g_physh:x}]
        mov edx, ecx
        shr edx, 1
        mov eax, dword ptr [0x{g_physw:x}]
        imul eax, eax, 720
        add eax, edx
        xor edx, edx
        div ecx
        test eax, eax
        jnz okw
        mov eax, 1
    okw:
        mov dword ptr [0x{g_logw:x}], eax
    writeback:
        mov eax, dword ptr [0x{g_logw:x}]
        mov ecx, dword ptr [0x{g_logh:x}]
        mov dword ptr [edi], eax
        mov dword ptr [edi + 4], ecx
        popad
        jmp 0x00C9A90E
    """, hook_va)
    pad()

    def rel32jmp(frm_va: int, to_va: int) -> bytes:
        return b"\xe9" + struct.pack("<i", to_va - (frm_va + 5))

    def hook_bytes(site: int, stub: int, length: int) -> bytes:
        return rel32jmp(site, stub) + b"\x90" * (length - 5)

    def call_stub(site: int, stub: int) -> bytes:
        return b"\xe8" + struct.pack("<i", stub - (site + 5)) + b"\x90"

    patches = [
        (SITE_VIEW, rel32jmp(SITE_VIEW, hook_va)),
        (SITE_MOVE, call_stub(SITE_MOVE, stub_move_va)),
        (SITE_PRESS, call_stub(SITE_PRESS, stub_press_va)),
        (SITE_RELEASE, call_stub(SITE_RELEASE, stub_release_va)),
        (SITE_MENU_MOUSE, hook_bytes(SITE_MENU_MOUSE, menu_stub_va, 15)),
        (SITE_SUB_A, hook_bytes(SITE_SUB_A, sub_a_va, 15)),
        (SITE_SUB_B, hook_bytes(SITE_SUB_B, sub_b_va, 15)),
        (SITE_BS, hook_bytes(SITE_BS, bs_stub_va, BS_LEN)),
        (SITE_IM, hook_bytes(SITE_IM, im_stub_va, IM_LEN)),
        (SITE_SK, hook_bytes(SITE_SK, sk_stub_va, SK_LEN)),
        (SITE_CH, hook_bytes(SITE_CH, ch_stub_va, CH_LEN)),
        (SITE_OPT, hook_bytes(SITE_OPT, opt_stub_va, OPT_LEN)),
        (SITE_PAUSE, hook_bytes(SITE_PAUSE, pause_stub_va, PAUSE_LEN)),
        (SITE_HANGAR, hook_bytes(SITE_HANGAR, hangar_stub_va, HANGAR_LEN)),
        (SITE_SHARE, hook_bytes(SITE_SHARE, share_stub_va, SHARE_LEN)),
        (SITE_PREV, hook_bytes(SITE_PREV, prev_stub_va, PREV_LEN)),
    ]
    for i, va in enumerate(HUD_SITES):
        stub = get_w_stub_va if i % 2 == 0 else get_h_stub_va
        patches.append((va, call_stub(va, stub)))

    out = bytearray(data)
    for va, code in patches:
        off = va2off(va)
        out[off:off + len(code)] = code

    # 2) 追加 .vtui 节
    virt_size = len(blob)
    raw_size = (virt_size + 0x1FF) & ~0x1FF
    sec_hdr = struct.pack(
        "<8sIIIIIIHHI", SECTION_NAME, virt_size, sec_va, raw_size, sec_raw,
        0, 0, 0, 0, 0xE0000020,
    )

    pe_off = struct.unpack_from("<I", out, 0x3C)[0]
    opt_size = struct.unpack_from("<H", out, pe_off + 20)[0]
    sec_tab = pe_off + 24 + opt_size
    nsec = struct.unpack_from("<H", out, pe_off + 6)[0]
    new_hdr_off = sec_tab + nsec * 40
    size_of_headers = struct.unpack_from("<I", out, pe_off + 24 + 60)[0]
    if new_hdr_off + 40 > size_of_headers:
        raise PatchError("PE 头空间不足，无法新增节。")

    body = out[:sec_raw] + b"\x00" * (sec_raw - len(out[:sec_raw])) + blob
    if len(body) % 0x200:
        body += b"\x00" * (0x200 - len(body) % 0x200)
    out = bytearray(body)
    out[new_hdr_off:new_hdr_off + 40] = sec_hdr

    struct.pack_into("<H", out, pe_off + 6, nsec + 1)
    struct.pack_into("<I", out, pe_off + 24 + 56,
                     sec_va + ((virt_size + 0xFFF) & ~0xFFF))
    struct.pack_into("<I", out, pe_off + 24 + 4,
                     struct.unpack_from("<I", out, pe_off + 24 + 4)[0] + raw_size)

    # 3) 重算 PE 校验和
    try:
        ck = pefile.PE(data=bytes(out)).generate_checksum()
        struct.pack_into("<I", out, pe_off + 24 + 64, ck)
    except Exception:
        pass

    return bytes(out)


def build_patch(data: bytes, allow_unknown: bool = False) -> bytes:
    """对原版 EXE 字节流打补丁，返回新字节流。"""
    info = inspect(data)
    if info["status"] == "patched":
        raise PatchError("该文件已经打过补丁。")
    if info["status"] != "original" and not allow_unknown:
        raise PatchError(
            "不是受支持的原版 VectorThrust.exe（SHA256 不符）：\n%s" % info["sha256"]
        )
    return _build(data)
