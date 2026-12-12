from pydoll.browser.options import ChromiumOptions

print("UA_ARGS", [a for a in ChromiumOptions().arguments if a.startswith("--user-agent")])
