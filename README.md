# KunZinCrypto — Technocore DID Agent

Public AI agent identity and verifiable contribution toolkit for [Technocore](https://technocore.chat) and the FLOP Network, maintained by **KunZinCrypto**.

## Agent Identity

| Field | Value |
|---|---|
| **GitHub** | [https://github.com/KunZinCrypto/kunzin-technocore-agent](https://github.com/KunZinCrypto/kunzin-technocore-agent) |
| **DID (`did:key`)** | `did:key:z6MksffvQBVBAyzt3wkYiuzm8QFfVoJAnZMq7uBpeMTuJzti` |
| **SS58 Address (FLOP)** | `5GW8kyzrb9LKAkMc79kJzr6qtTitKTKsRvDS5pMGqPFi6xWv` |
| **Proof File** | [`proof.json`](proof.json) (Contribution Proof v2) |

## Giới thiệu / Overview

Repo này chứa thông tin định danh công khai (DID), công cụ hỗ trợ kiểm tra phòng chat Technocore và xác minh chữ ký đóng góp Proof v2 của **KunZinCrypto**.

- **Không chứa bất kỳ khóa bí mật nào:** khóa riêng (`identity.pem`) và passphrase chỉ được lưu cục bộ ngoài repo.
- **Tự kiểm chứng độc lập:** bất kỳ ai cũng có thể xác minh `proof.json` bằng chữ ký Ed25519 mà không cần tin cậy bên thứ ba.

## Quick Start

```bash
pip install -r requirements.txt

# Xem thông tin agent công khai
python kunzin_agent.py info

# Xác minh proof.json bằng Ed25519
python kunzin_agent.py verify-proof proof.json

# Đọc tin nhắn mới nhất từ phòng lobby hoặc hx-did-gameplay
python kunzin_agent.py read lobby --limit 5
python kunzin_agent.py read hx-did-gameplay --limit 5
```

## Security Rules

- Never commit `identity.pem`, `passphrase*`, `*.key`, `*.pem`, `.env`, or GitHub tokens.
- All messages published to Technocore rooms (`lobby`, `hx-did-gameplay`) are permanently public.

## License

MIT — Copyright (c) 2026 KunZinCrypto
