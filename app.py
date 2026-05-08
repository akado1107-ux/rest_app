import streamlit as st
from datetime import datetime
import pandas as pd
from pathlib import Path

# =========================
# 休憩管理コーチ App
# =========================

st.set_page_config(
    page_title="休憩管理コーチ",
    page_icon="🧘",
    layout="centered"
)

LOG_FILE = Path("rest_log.csv")

PLACES = [
    "自宅",
    "図書館・自習室",
    "カフェ",
    "電車",
    "徒歩移動中",
    "ジム後",
    "バイト前",
    "バイト後",
    "その他",
]

FATIGUES = [
    "頭が熱い",
    "眠い",
    "思考が暴走している",
    "集中が切れた",
    "首肩が重い",
    "呼吸が浅い",
    "体がだるい",
    "目が疲れた",
    "運動後でぼーっとする",
    "限界に近い",
]

TIMES = ["5分", "10分", "15分", "30分"]
NEXT_ACTIONS = ["数学", "読書", "Python", "筋トレ", "バイト", "睡眠", "外出", "未定"]


def time_to_minutes(time_label: str) -> int:
    return int(time_label.replace("分", ""))


def get_place_constraint(place: str) -> str:
    constraints = {
        "自宅": "横になれるため、脱力・呼吸・情報遮断を深く使えます。",
        "図書館・自習室": "静かさを保ちつつ、席を離れる・遠くを見る・短く歩くのが有効です。",
        "カフェ": "刺激が多いため、完全回復よりも視線を外し、情報入力を減らす方針が適します。",
        "電車": "移動中なので、目・呼吸・肩の脱力を中心にします。スマホ休憩は避けます。",
        "徒歩移動中": "歩行自体を休憩として使い、考えすぎず視野を広げます。",
        "ジム後": "神経疲労と呼吸疲労を抜くため、低刺激・水分・超低速歩行を優先します。",
        "バイト前": "眠くなりすぎないよう、落ち着きと軽い覚醒を両立します。",
        "バイト後": "刺激を減らし、作業再開よりも回復・睡眠準備を優先します。",
        "その他": "その場でできる範囲で、呼吸・視覚・情報遮断を中心にします。",
    }
    return constraints.get(place, constraints["その他"])


def get_fatigue_policy(fatigue: str) -> str:
    policies = {
        "頭が熱い": "脳の処理を止め、遠景・呼吸・無言状態で熱を下げる。",
        "眠い": "完全に寝るか、軽い歩行と光で覚醒を戻す。中途半端なスマホ休憩は避ける。",
        "思考が暴走している": "言語思考を止め、身体感覚と呼吸へ注意を戻す。",
        "集中が切れた": "刺激を増やすのではなく、短く離れて再開対象を1つに絞る。",
        "首肩が重い": "姿勢固定を解除し、肩・首・目・呼吸を緩める。",
        "呼吸が浅い": "吐く息を長めにして、胸郭・みぞおち・肩の緊張を落とす。",
        "体がだるい": "低強度の動きか横になっての回復を選び、無理に集中へ戻さない。",
        "目が疲れた": "近距離視を止め、遠景・まばたき・画面遮断を優先する。",
        "運動後でぼーっとする": "水分補給、呼吸、低速歩行で神経系を通常状態へ戻す。",
        "限界に近い": "作業再開を前提にせず、刺激遮断と安全な休養を優先する。",
    }
    return policies.get(fatigue, "刺激を減らし、呼吸・視覚・軽い歩行で回復する。")


def build_routine(place: str, fatigue: str, minutes: int, next_action: str) -> list[str]:
    # 強疲労は場所よりも安全・低刺激優先
    if fatigue == "限界に近い":
        if minutes <= 10:
            return [
                f"0〜{minutes}分：画面・通知・会話を切り、目を閉じる。可能なら座って頭を預ける。",
                "作業再開は前提にしない。強い頭痛・息苦しさ・めまい・胸痛がある場合は休養・相談を優先。",
            ]
        return [
            "0〜5分：水分補給。画面・通知を切る。",
            "5〜20分：横になれるなら横になる。無理なら椅子で頭を預ける。",
            f"20〜{minutes}分：再開せず、体調確認。回復しなければ休養継続。",
        ]

    # 場所×疲労の主要分岐
    if place == "自宅":
        if fatigue in ["思考が暴走している", "頭が熱い", "呼吸が浅い"]:
            base = ["仰向け膝立て", "4-6呼吸", "天井を見る or 目を閉じる", "次の行動を1つだけ確認"]
        elif fatigue == "眠い":
            base = ["5〜15分だけ横になる", "起きたら水分補給", "軽く歩く", "低負荷作業から再開"]
        elif fatigue in ["首肩が重い", "目が疲れた"]:
            base = ["仰向け膝立て", "首肩脱力", "遠くを見る", "座り姿勢を作り直す"]
        else:
            base = ["画面から離れる", "4-6呼吸", "軽く歩く", "次の作業を1つだけ決める"]

    elif place == "図書館・自習室":
        if fatigue in ["思考が暴走している", "頭が熱い"]:
            base = ["席を立つ", "館内または外を静かに歩く", "窓・遠景を見る", "戻ったら作業を1つに絞る"]
        elif fatigue == "眠い":
            base = ["席を立つ", "明るい場所で歩く", "水分補給", "戻ったら軽い作業から再開"]
        elif fatigue in ["目が疲れた", "首肩が重い"]:
            base = ["画面・本から目を離す", "遠景を見る", "肩を下げる", "姿勢を作り直す"]
        else:
            base = ["机から離れる", "静かに歩く", "4-6呼吸", "次の1問だけ決める"]

    elif place == "カフェ":
        if fatigue in ["思考が暴走している", "頭が熱い"]:
            base = ["スマホを伏せる", "外を見る", "飲み物をゆっくり飲む", "頭の中で説明しない時間を作る"]
        elif fatigue == "眠い":
            base = ["立てるなら一度立つ", "店外または店内を短く歩く", "水分補給", "作業を軽めに戻す"]
        else:
            base = ["画面から離れる", "外を見る", "吐く息を長めにする", "次の作業を1つだけ確認"]

    elif place == "電車":
        if fatigue == "眠い":
            base = ["スマホを閉じる", "目を閉じる", "降車前に軽く姿勢を起こす", "到着後に水分補給"]
        elif fatigue in ["目が疲れた", "頭が熱い", "思考が暴走している"]:
            base = ["スマホを閉じる", "遠くを見る or 目を閉じる", "肩を下げる", "吐く息を長めにする"]
        else:
            base = ["スマホを閉じる", "足裏を感じる", "肩と顎を緩める", "次の予定だけ確認"]

    elif place == "徒歩移動中":
        base = ["スマホを見ない", "遠くを見る", "歩幅を作りすぎない", "呼吸を止めずに歩く"]

    elif place == "ジム後":
        if fatigue in ["運動後でぼーっとする", "呼吸が浅い", "体がだるい"]:
            base = ["座って水分補給", "4-6呼吸", "超低速歩行", "数学・SNSにすぐ戻らない"]
        else:
            base = ["水分補給", "ゆっくり歩く", "呼吸を落ち着ける", "帰宅後の次行動を1つだけ決める"]

    elif place == "バイト前":
        base = ["スマホ刺激を減らす", "呼吸を整える", "肩を下げる", "バイト開始後の最初の行動だけ確認"]

    elif place == "バイト後":
        base = ["画面刺激を減らす", "水分補給", "4-6呼吸", "睡眠または低負荷行動へ移る"]

    else:
        base = ["画面から離れる", "4-6呼吸", "遠くを見る", "次の行動を1つに絞る"]

    return scale_routine(base, minutes, next_action)


def scale_routine(base: list[str], minutes: int, next_action: str) -> list[str]:
    if minutes == 5:
        return [
            f"0〜2分：{base[0]}",
            f"2〜4分：{base[1] if len(base) > 1 else '4-6呼吸'}",
            f"4〜5分：{restart_action(next_action)}",
        ]
    if minutes == 10:
        return [
            f"0〜2分：{base[0]}",
            f"2〜5分：{base[1] if len(base) > 1 else '4-6呼吸'}",
            f"5〜8分：{base[2] if len(base) > 2 else '遠くを見る'}",
            f"8〜10分：{restart_action(next_action)}",
        ]
    if minutes == 15:
        return [
            f"0〜3分：{base[0]}",
            f"3〜7分：{base[1] if len(base) > 1 else '4-6呼吸'}",
            f"7〜12分：{base[2] if len(base) > 2 else '遠くを見る or ゆっくり歩く'}",
            f"12〜15分：{restart_action(next_action)}",
        ]
    return [
        f"0〜5分：{base[0]}",
        f"5〜12分：{base[1] if len(base) > 1 else '4-6呼吸'}",
        f"12〜22分：{base[2] if len(base) > 2 else '遠くを見る or ゆっくり歩く'}",
        f"22〜30分：{restart_action(next_action)}",
    ]


def restart_action(next_action: str) -> str:
    actions = {
        "数学": "次に扱う定義・命題・問題を1つだけ決める。証明全体は考えない。",
        "読書": "読む範囲を1段落または1ページに限定する。",
        "Python": "次に書く処理を1つだけ決める。全体設計に戻らない。",
        "筋トレ": "最初の種目と注意点を1つだけ確認する。",
        "バイト": "開始後の最初の行動だけ確認する。",
        "睡眠": "作業再開せず、照明・スマホ刺激を下げる。",
        "外出": "持ち物と移動開始だけ確認する。",
        "未定": "今からやる行動を1つだけ決める。",
    }
    return actions.get(next_action, actions["未定"])


def get_avoid_list(place: str, fatigue: str, next_action: str) -> list[str]:
    avoid = ["SNS", "短動画", "目的のない調べ物"]

    if fatigue in ["思考が暴走している", "頭が熱い"]:
        avoid.append("頭の中で説明を続けること")
    if fatigue == "眠い":
        avoid.append("横になりながらスマホ")
    if fatigue in ["目が疲れた", "首肩が重い"]:
        avoid.append("前かがみ姿勢でのスマホ")
    if next_action == "睡眠":
        avoid.append("作業再開")
    if place == "ジム後":
        avoid.append("運動直後の数学・高負荷思考")

    return avoid


def get_restart_condition(fatigue: str, next_action: str) -> str:
    if fatigue == "限界に近い":
        return "無理に再開しない。強い不調が残る場合は休養を優先。"
    if next_action == "睡眠":
        return "再開ではなく睡眠準備へ移る。"
    return "呼吸が落ち着き、肩の力が抜け、次にやることが1つに絞れたら再開。"


def save_log(place, fatigue, time_label, next_action, recovery_score, memo):
    row = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "place": place,
        "fatigue": fatigue,
        "time": time_label,
        "next_action": next_action,
        "recovery_score": recovery_score,
        "memo": memo,
    }

    df_new = pd.DataFrame([row])
    if LOG_FILE.exists():
        df_old = pd.read_csv(LOG_FILE)
        df = pd.concat([df_old, df_new], ignore_index=True)
    else:
        df = df_new
    df.to_csv(LOG_FILE, index=False, encoding="utf-8-sig")


def load_log():
    if LOG_FILE.exists():
        return pd.read_csv(LOG_FILE)
    return pd.DataFrame()


# =========================
# UI
# =========================

st.title("🧘 休憩管理コーチ")
st.caption("場所・疲労・時間・次の行動から、短時間休憩を提案します。")

with st.sidebar:
    st.header("入力")
    place = st.selectbox("場所", PLACES)
    fatigue = st.selectbox("疲労タイプ", FATIGUES)
    time_label = st.selectbox("休憩時間", TIMES, index=2)
    next_action = st.selectbox("次の行動", NEXT_ACTIONS)

minutes = time_to_minutes(time_label)

if st.button("休憩プランを作る", type="primary"):
    st.session_state["plan_created"] = True

if st.session_state.get("plan_created", False):
    st.subheader("状態判断")
    st.write(f"現在は **{place}** で **{fatigue}** 状態です。次の行動は **{next_action}**。")

    st.subheader("場所による制約")
    st.info(get_place_constraint(place))

    st.subheader("休憩方針")
    st.write(get_fatigue_policy(fatigue))

    st.subheader("具体ルーティン")
    routine = build_routine(place, fatigue, minutes, next_action)
    for item in routine:
        st.write("- " + item)

    st.subheader("禁止事項")
    for item in get_avoid_list(place, fatigue, next_action):
        st.write("- " + item)

    st.subheader("再開条件")
    st.success(get_restart_condition(fatigue, next_action))

    st.divider()
    st.subheader("休憩後ログ")
    st.caption("休憩後に記録すると、後で自分に効く休憩を確認できます。")

    recovery_score = st.slider("回復度", 1, 5, 3)
    memo = st.text_input("メモ", placeholder="例：遠景が効いた / スマホを見て回復しなかった")

    if st.button("ログを保存"):
        save_log(place, fatigue, time_label, next_action, recovery_score, memo)
        st.success("ログを保存しました。")

st.divider()

with st.expander("ログを見る"):
    log_df = load_log()
    if log_df.empty:
        st.write("まだログはありません。")
    else:
        st.dataframe(log_df, use_container_width=True)

        st.subheader("平均回復度")
        by_fatigue = log_df.groupby("fatigue")["recovery_score"].mean().sort_values(ascending=False)
        st.bar_chart(by_fatigue)

    