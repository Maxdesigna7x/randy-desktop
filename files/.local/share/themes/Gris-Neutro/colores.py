from gi.repository import Gio
from pathlib import Path
import re,sys
r=Gio.Resource.load('/usr/share/gnome-shell/gnome-shell-theme.gresource')
css=r.lookup_data('/org/gnome/shell/theme/gnome-shell-dark.css',0).get_data().decode()
colors={'36363a':'292929','222226':'222222','2e2e33':'292929','38383b':'343434','47474c':'404040','424247':'404040','4a4a4f':'494949','56565c':'555555','fafafb':'fafafa'}
for orig,new in colors.items():
 css=css.replace('#'+orig,'#'+new)
 rgb=lambda x:', '.join(str(v) for v in bytes.fromhex(x))
 css=css.replace('rgba('+rgb(orig)+',','rgba('+rgb(new)+',')
dest=Path(sys.argv[1])
dest.mkdir(parents=True,exist_ok=True)
if sys.argv[2]=='gdm':
 css=css.replace('-st-accent-color','#636363').replace('-st-accent-fg-color','#ffffff')
 css+='''\n#lockDialogGroup {
 background-color: #101010;
 background-image: url("/usr/local/share/gnome-gris/fondo.png");
 background-size: cover;
 background-repeat: no-repeat;
}\n'''
css+='''
/* Acceso y desbloqueo: gris neutro */
.login-dialog .login-dialog-prompt-layout,
.unlock-dialog .login-dialog-prompt-layout {
  width: 448px;
  padding-top: 48px;
}
.login-dialog .user-widget.vertical .user-widget-label,
.unlock-dialog .user-widget.vertical .user-widget-label {
  font-weight: 700;
  font-size: 25px;
  margin-bottom: 12px;
  color: #fafafa;
}
.login-dialog .user-widget.vertical .user-icon.user-avatar,
.unlock-dialog .user-widget.vertical .user-icon.user-avatar {
  box-shadow: none;
}
.login-dialog .login-dialog-button-box,
.unlock-dialog .login-dialog-button-box {
  height: 48px;
}
.login-dialog .login-dialog-button.cancel-button,
.unlock-dialog .login-dialog-button.cancel-button {
  margin: 4px 0;
  padding: 12px;
}
.login-dialog .login-dialog-prompt-entry-area,
.unlock-dialog .login-dialog-prompt-entry-area {
  margin: 7px 20px;
}
.login-dialog .login-dialog-prompt-entry,
.unlock-dialog .login-dialog-prompt-entry {
  border-radius: 9px;
  background-color: #202022;
  color: #fafafa;
  padding: 4px 9px;
  font-size: 14px;
  box-shadow: inset 0 0 0 1px #555555;
  selection-background-color: #535353;
  selected-color: #ffffff;
}
.login-dialog .login-dialog-prompt-entry:hover,
.unlock-dialog .login-dialog-prompt-entry:hover {
  background-color: #252525;
}
.login-dialog .login-dialog-prompt-entry:focus,
.unlock-dialog .login-dialog-prompt-entry:focus {
  background-color: #202022;
  color: #ffffff;
  box-shadow: inset 0 0 0 2px #909090 !important;
}
.login-dialog .login-dialog-prompt-entry StLabel.hint-text,
.unlock-dialog .login-dialog-prompt-entry StLabel.hint-text {
  color: #909090;
  margin-left: 0;
}
.login-dialog .login-dialog-prompt-entry StIcon.peek-password,
.unlock-dialog .login-dialog-prompt-entry StIcon.peek-password {
  icon-size: 16px;
  color: #ffffff;
}
'''
out=dest/'gnome-shell-dark.css'
tmp=out.with_suffix('.tmp')
tmp.write_text(css)
tmp.replace(out)
