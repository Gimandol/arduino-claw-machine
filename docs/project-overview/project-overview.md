# Project Overview / 프로젝트 개요 / プロジェクト概要

## 1. Basic Information / 기본 정보 / 基本情報

- **Project Name:** Arduino-Controlled Claw Machine (인형뽑기 / クレーンゲーム)
- **Institution:** Doshisha University (도시샤대학 / 同志社大学)
- **Team & Role:** 4-member student engineering team — Repository author served as **Control, Circuit, Firmware & Simulation Lead** (4인 팀 중 제어·회로·펌웨어·시뮬레이션 총괄 담당 / 4名チームにて制御・回路・ファームウェア・シミュレーションを担当)
- **Department:** Mechanical Systems Engineering (기계시스템공학과 / 機械システム工学科)
- **Course Context:** Mechanical Manufacturing & Mechatronics Engineering Assignment

## 2. Purpose / 목적 / 目的

**KR:** 학교에서 제공하는 알루미늄 소재와 볼트·너트 체결 부품을 중심으로 물리적인 크레인 게임을 직접 설계·제작하고, Arduino Uno R3, DC 기어드 모터 3축, 솔레노이드, TCRT5000 반사형 적외선 센서, I2C LCD를 통합하여 안정적으로 동작하는 메카트로닉스 시스템을 완성하는 것이 목표입니다.

**JP:** 大学から支給されるアルミニウム材およびボルト・ナット締結部品を基本に物理的なクレーンゲームを設計・製作し、Arduino Uno R3・3軸DCギヤードモータ・ソレノイド・TCRT5000反射型赤外線センサ・I2C LCDを統合した信頼性の高いメカトロニクスシステムを構築することを目的としています。

## 3. Design Philosophy / 설계 철학 / 設計方針

- **Practical manufacturability / 가공 가능성 / 加工性:** 대학 실습실 장비로 가공 가능한 구조(용접 대신 볼트·너트 체결, 모듈식 조립, 가공 부품 수 최소화).
- **Traceability / 이력 추적성 / 履歴管理:** 초기 구상, 중간 실험(2보드 UART·LDR·LED 시뮬레이션), 현재 단일 보드 설계, 향후 실기 검증 결과를 명확히 구분하여 보존.
- **Maintainability / 유지보수성 / 保守性:** 3학년 기계공학 전공생과 일본인 팀원이 모두 이해할 수 있는 한·일 병기 문서 및 주석.
