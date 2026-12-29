import { useState } from "react"

import { t } from "@/lib/text"
import { CopyButton } from "./CopyButton"

// Sends a form's fields, and shows what went wrong next to its button.
const Form = ({ fields, submit, onSubmit, done, danger, children }) => {
  const [state, setState] = useState({})

  const send = async (event) => {
    event.preventDefault()
    const form = event.currentTarget
    setState({ busy: true })
    try {
      await onSubmit(Object.fromEntries(new FormData(form)))
      form.reset()
      setState({ done: true })
    } catch (error) {
      console.error("Account request failed:", error)
      setState({ error: t.errors[error.code] ?? t.dialogFailed })
    }
  }

  return (
    <form className="form" onSubmit={send}>
      {fields.map(({ label, ...input }) => (
        <label key={input.name}>
          {label}
          <input className="field" required {...input} />
        </label>
      ))}
      {state.error && <p role="alert" style={{ color: "#C2413A" }}>{state.error}</p>}
      {state.done && done && <p role="status" className="g">{done}</p>}
      <button className="btn go" disabled={state.busy} style={danger && { background: "#C2413A", borderColor: "#C2413A" }}>{submit}</button>
      {children}
    </form>
  )
}

const email = { name: "email", type: "email", autoComplete: "username", maxLength: 254 }
const known = { name: "password", type: "password", autoComplete: "current-password", maxLength: 128 }
const chosen = { type: "password", autoComplete: "new-password", minLength: 8, maxLength: 128 }

const MODES = {
  signIn: { path: "/sign-in", fields: () => [{ ...email, label: t.email }, { ...known, label: t.password }] },
  signUp: { path: "", fields: () => [{ ...email, label: t.email }, { ...chosen, name: "password", label: t.choosePassword }] },
  recover: {
    path: "/recover",
    fields: () => [
      { ...email, label: t.email },
      { name: "code", label: t.recoveryCode, autoComplete: "off", maxLength: 40 },
      { ...chosen, name: "password", label: t.newPassword },
    ],
  },
}

const SignedOut = ({ account, onDone, onPrivacy }) => {
  const [mode, setMode] = useState("signIn")
  const { path, fields } = MODES[mode]
  const text = t.account[mode]

  const submit = async (form) => {
    await account.enter(path, form)
    if (mode === "signIn") onDone()
  }

  return (
    <div className="card" style={{ gap: 18 }}>
      <h1 className="d" style={{ fontSize: 30 }}>{text.title}</h1>
      <p className="m" style={{ lineHeight: 1.6 }}>{text.about}</p>
      <Form key={mode} fields={fields()} submit={text.submit} onSubmit={submit} />
      <div style={{ display: "flex", flexDirection: "column" }}>
        {Object.keys(MODES).filter((other) => other !== mode).map((other) => (
          <button className="text" key={other} onClick={() => setMode(other)}>{t.account[other].link}</button>
        ))}
        <button className="text" onClick={onPrivacy}>{t.privacy}</button>
      </div>
    </div>
  )
}

const RecoveryCode = ({ account, onDone }) => (
  <div className="card" style={{ gap: 18 }}>
    <h1 className="d" style={{ fontSize: 30 }}>{t.saveCode}</h1>
    <p className="m" style={{ lineHeight: 1.6 }}>{t.saveCodeText}</p>
    <div className="code">{account.recoveryCode}</div>
    <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
      <CopyButton text={account.recoveryCode} />
      <button className="btn" onClick={() => { account.codeSaved(); onDone() }}>{t.codeSaved}</button>
    </div>
  </div>
)

const SignedIn = ({ account, onLeave }) => (
  <>
    <div className="card">
      <h1 className="d" style={{ fontSize: 30 }}>{t.yourAccount}</h1>
      <p className="m" style={{ lineHeight: 1.6, overflowWrap: "anywhere" }}>{t.signedInAs(account.email)}</p>
      <button className="btn" style={{ alignSelf: "flex-start" }} onClick={() => onLeave("/sign-out")}>{t.signOut}</button>
    </div>
    <div className="card">
      <h2 className="d" style={{ fontSize: 22 }}>{t.changePassword}</h2>
      <Form
        fields={[{ ...known, label: t.currentPassword }, { ...chosen, name: "new_password", label: t.newPassword }]}
        submit={t.changePassword}
        done={t.passwordChanged}
        onSubmit={account.changePassword}
      />
    </div>
    <details className="card">
      <summary style={{ cursor: "pointer", fontWeight: 600 }}>{t.deleteAccount}</summary>
      <p className="m" style={{ lineHeight: 1.6, margin: "12px 0" }}>{t.deleteAccountText}</p>
      <Form fields={[{ ...known, label: t.password }]} submit={t.deleteAccount} danger onSubmit={(form) => onLeave("/delete", form)} />
    </details>
  </>
)

export const Account = ({ account, onDone, onLeave, onPrivacy }) => (
  <div className="feed">
    <div className="col" style={{ maxWidth: 480 }}>
      {account.email === undefined && <div className="sk" style={{ height: 320 }} />}
      {account.email === null && <SignedOut account={account} onDone={onDone} onPrivacy={onPrivacy} />}
      {account.email && account.recoveryCode && <RecoveryCode account={account} onDone={onDone} />}
      {account.email && !account.recoveryCode && <SignedIn account={account} onLeave={onLeave} />}
    </div>
  </div>
)
