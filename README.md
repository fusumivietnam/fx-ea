# FX-EA — V0.0

Nền tảng nghiên cứu và phát triển Expert Advisor đa cặp trên MetaTrader 5 (MQL5), với Python phục vụ nghiên cứu định lượng. V0.0 chỉ là hồ sơ nền tảng; chưa có EA thực thi hay kết quả kiểm định.

## Tài liệu
- [Project master](docs/PROJECT_MASTER.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Risk policy](docs/RISK_POLICY.md)
- [Backtest protocol](docs/BACKTEST_PROTOCOL.md)
- [Strategy specification](docs/STRATEGY_SPEC.md)
- [Knowledge index](knowledge/INDEX.md)
- [Agent instructions](AGENTS.md)
- [Changelog](CHANGELOG.md)

## Workflow
Issue → feature branch → review → test evidence → merge. MQL5 là execution engine; Python là research engine. Không triển khai tiền thật khi chưa có phê duyệt và bằng chứng kiểm định.

## Public repository policy
Chỉ lưu tài liệu và thành phần không nhạy cảm. Không đăng mã chiến lược độc quyền, tham số riêng, dữ liệu tài khoản, token, sách gốc hoặc báo cáo chứa dữ liệu riêng. Chưa chọn giấy phép mã nguồn.
