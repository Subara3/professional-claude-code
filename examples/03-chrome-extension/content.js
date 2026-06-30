// ページ内のテキスト入力欄・textarea を見張り、
// 「社外秘」が含まれていたら一度だけ警告する。自分用の見張り役。

const NG_WORD = "社外秘";
const warned = new WeakSet(); // 同じ欄で何度も警告しないための記録

document.addEventListener("input", (e) => {
  const el = e.target;
  if (!el || (el.tagName !== "TEXTAREA" && el.tagName !== "INPUT")) return;

  const value = el.value || "";
  if (value.includes(NG_WORD)) {
    if (warned.has(el)) return;
    warned.add(el);
    alert(`「${NG_WORD}」が入力されています。送信先を確認してください。`);
  } else {
    warned.delete(el); // 消したら、また警告できるよう戻す
  }
});
