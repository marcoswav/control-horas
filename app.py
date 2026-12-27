                            if cloud_error is not None or cloud_signature is None:
                                raise ValueError("No hay conexión válida con iCloud")
                            cloud_client, cloud_cal = icloud_calendar()
                            try:
                                latest_cloud = icloud_events(chosen_day, cloud_cal)
                                if icloud_fingerprint(latest_cloud) != cloud_signature:
                                    raise ValueError("Los eventos de iCloud cambiaron mientras editabas. Recarga antes de guardar.")
                                save_icloud_slots(cloud_cal, chosen_day, latest_cloud, new_slots)
                            finally:
                                cloud_client.close()
                        # Guardar solo los datos que han cambiado. Una falla posterior
                        # puede dejar un guardado parcial: se notifica sin reintentar automáticamente.
                        if real_changed:
                            changed_real = dict(real_intervals)
                            changed_real[chosen_day.isoformat()] = new_real
                            save_real_intervals(ws, changed_real, real_intervals)
                        if planned_changed:
                            try:
                                write_schedule(ws, schedule_base, schedule_exceptions)
                            except Exception as exc:
                                raise RuntimeError("Las franjas reales o iCloud podrían haberse guardado, pero falló el horario azul. Recarga antes de volver a guardar") from exc
                        st.session_state[event_key] = signature
                        st.toast("Franjas guardadas correctamente")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"No se pudo guardar el horario: {exc}")
            st.caption("Cada día nuevo empieza sin franjas. «Vaciar planificadas» elimina las azules del día al guardar. Las rosas no alteran por sí solas las horas registradas.")
            if chosen_day <= DEADLINE:
                plan = recovery_plan(records, today, DEADLINE, expected_hist - worked_hist)
                if plan is not None:
                    _, needed, _, _, _ = plan
                    st.caption(f"Para llegar al 15/12/2026, las horas pendientes estimadas desde hoy son {fmt(needed)}. El horario es orientativo; registra las horas reales por separado.")



if show_section("utilidades"):
    if any(show_section(x) for x in ("cronometro", "registro", "resumen", "balance", "historial", "horario")):
        st.divider()
    st.markdown("### Herramientas y conexión con iCloud")
    actions_a, actions_b, actions_c = st.columns(3)
    with actions_a:
        if st.button("🔄 Recargar Google Sheets", width="stretch"):
            refresh()
    with actions_b:
        spreadsheet_id = st.secrets.get("spreadsheet_id", "1FuKT6RSIbmgQlr7LdSiYBHkuMguhfN4Yd_8OPsdCt6E")
        st.link_button("📊 Google Sheets", f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/edit", width="stretch")
    with actions_c:
        if st.button("🛠 Reparar formato y motivos de la hoja", width="stretch"):
            try:
                repair_sheet(ws, records)
                st.success("Formato y motivos corregidos. Recargando...")
                refresh()
            except Exception as exc:
                st.error(f"No se pudo reparar la hoja: {exc}")
    with st.expander("Comprobar conexión con iCloud"):
        if st.button("Comprobar conexión con iCloud", key="check_icloud"):
            try:
                obtener_calendario_icloud()
                st.success("Conexión correcta. Calendario Trabajo encontrado.")
            except Exception:
                st.error("No se pudo conectar al calendario Trabajo. Revisa las credenciales y el nombre.")


