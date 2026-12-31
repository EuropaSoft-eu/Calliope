use rfd::AsyncFileDialog;
use serde::Serialize;
use std::fs;
use std::path::{Path, PathBuf};
use std::sync::Mutex;
use tauri::{AppHandle, Emitter, Manager, RunEvent, State};

#[derive(Clone, Serialize)]
#[serde(rename_all = "camelCase")]
struct DesktopFile {
    path: String,
    name: String,
    content: String,
}

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
struct SavedFile {
    path: String,
    name: String,
}

#[derive(Default)]
struct PendingFiles {
    files: Vec<DesktopFile>,
    errors: Vec<String>,
}

#[derive(Default)]
struct PendingState(Mutex<PendingFiles>);

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
struct PendingPayload {
    files: Vec<DesktopFile>,
    errors: Vec<String>,
}

fn is_markdown(path: &Path) -> bool {
    path.extension()
        .and_then(|extension| extension.to_str())
        .map(|extension| matches!(extension.to_ascii_lowercase().as_str(), "md" | "markdown"))
        .unwrap_or(false)
}

fn file_descriptor(path: &Path) -> SavedFile {
    SavedFile {
        path: path.to_string_lossy().into_owned(),
        name: path
            .file_name()
            .and_then(|name| name.to_str())
            .unwrap_or("Sans titre.md")
            .to_string(),
    }
}

fn queue_file(app: &AppHandle, path: PathBuf) {
    if !is_markdown(&path) {
        return;
    }
    let result = fs::read_to_string(&path);
    let state = app.state::<PendingState>();
    let mut pending = match state.0.lock() {
        Ok(pending) => pending,
        Err(_) => return,
    };
    match result {
        Ok(content) => {
            let descriptor = file_descriptor(&path);
            pending.files.push(DesktopFile {
                path: descriptor.path,
                name: descriptor.name,
                content,
            });
        }
        Err(error) => {
            pending.errors.push(format!(
                "Impossible d’ouvrir « {} » : {}",
                path.display(),
                error
            ));
        }
    }
    drop(pending);
    let _ = app.emit("calliope://files-pending", ());
}

#[tauri::command]
fn take_pending_files(state: State<'_, PendingState>) -> Result<PendingPayload, String> {
    let mut pending = state
        .0
        .lock()
        .map_err(|_| "La file des fichiers n’est pas disponible".to_string())?;
    Ok(PendingPayload {
        files: std::mem::take(&mut pending.files),
        errors: std::mem::take(&mut pending.errors),
    })
}

#[tauri::command]
async fn open_desktop_file(app: AppHandle) -> Result<(), String> {
    let selected = AsyncFileDialog::new()
        .set_title("Ouvrir un document Markdown")
        .add_filter("Markdown", &["md", "markdown"])
        .pick_file()
        .await;
    if let Some(file) = selected {
        queue_file(&app, file.path().to_path_buf());
    }
    Ok(())
}

#[tauri::command]
fn save_desktop_file(path: String, content: String) -> Result<SavedFile, String> {
    let path = PathBuf::from(path);
    if !is_markdown(&path) {
        return Err("Choisissez un fichier .md ou .markdown".to_string());
    }
    fs::write(&path, content).map_err(|error| {
        format!(
            "Impossible d’enregistrer « {} » : {}",
            path.display(),
            error
        )
    })?;
    Ok(file_descriptor(&path))
}

#[tauri::command]
async fn save_desktop_file_as(
    default_name: String,
    content: String,
) -> Result<Option<SavedFile>, String> {
    let selected = AsyncFileDialog::new()
        .set_title("Enregistrer le document Markdown")
        .set_file_name(default_name)
        .add_filter("Markdown", &["md", "markdown"])
        .save_file()
        .await;
    let Some(file) = selected else {
        return Ok(None);
    };
    let path = file.path().to_path_buf();
    if !is_markdown(&path) {
        return Err("Choisissez un fichier .md ou .markdown".to_string());
    }
    fs::write(&path, content).map_err(|error| {
        format!(
            "Impossible d’enregistrer « {} » : {}",
            path.display(),
            error
        )
    })?;
    Ok(Some(file_descriptor(&path)))
}

#[cfg(target_os = "macos")]
fn handle_run_event(app: &AppHandle, event: RunEvent) {
    if let RunEvent::Opened { urls } = event {
        for url in urls {
            if let Ok(path) = url.to_file_path() {
                queue_file(app, path);
            }
        }
    }
}

#[cfg(not(target_os = "macos"))]
fn handle_run_event(_app: &AppHandle, _event: RunEvent) {}

fn main() {
    tauri::Builder::default()
        .manage(PendingState::default())
        .invoke_handler(tauri::generate_handler![
            take_pending_files,
            open_desktop_file,
            save_desktop_file,
            save_desktop_file_as
        ])
        .setup(|app| {
            for path in std::env::args_os().skip(1).map(PathBuf::from) {
                queue_file(app.handle(), path);
            }
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("Erreur lors de la construction de Calliope")
        .run(handle_run_event);
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn accepts_markdown_extensions_only() {
        assert!(is_markdown(Path::new("document.md")));
        assert!(is_markdown(Path::new("document.MARKDOWN")));
        assert!(!is_markdown(Path::new("document.txt")));
        assert!(!is_markdown(Path::new("document")));
    }

    #[test]
    fn descriptor_preserves_path_and_name() {
        let descriptor = file_descriptor(Path::new("/tmp/Exemple.md"));
        assert_eq!(descriptor.path, "/tmp/Exemple.md");
        assert_eq!(descriptor.name, "Exemple.md");
    }
}
