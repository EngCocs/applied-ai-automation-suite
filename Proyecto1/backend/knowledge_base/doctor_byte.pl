

:- use_module(library(lists)).

% ------------------------------------------------------------
%  HECHOS: Sintomas (15 sintomas comunes de PC)
% ------------------------------------------------------------

sintoma(pantalla_azul).
sintoma(se_apaga_solo).
sintoma(no_enciende).
sintoma(lentitud_extrema).
sintoma(ruido_ventilador).
sintoma(sobrecalentamiento).
sintoma(pantalla_sin_imagen).
sintoma(reinicios_inesperados).
sintoma(errores_disco).
sintoma(archivos_corrompidos).
sintoma(internet_lento).
sintoma(wifi_no_conecta).
sintoma(sonido_no_funciona).
sintoma(teclado_no_responde).
sintoma(sistema_congela).

% ------------------------------------------------------------
%  HECHOS: Fallas diagnosticables (10 fallas)
% ------------------------------------------------------------

falla(fallo_ram,
    [pantalla_azul, reinicios_inesperados, sistema_congela, lentitud_extrema]).

falla(fallo_disco_duro,
    [errores_disco, archivos_corrompidos, lentitud_extrema, sistema_congela]).

falla(sobrecalentamiento_cpu,
    [sobrecalentamiento, se_apaga_solo, ruido_ventilador, reinicios_inesperados]).

falla(fuente_poder_defectuosa,
    [no_enciende, se_apaga_solo, reinicios_inesperados]).

falla(fallo_tarjeta_video,
    [pantalla_sin_imagen, pantalla_azul, sistema_congela]).

falla(infeccion_malware,
    [lentitud_extrema, archivos_corrompidos, sistema_congela, reinicios_inesperados]).

falla(fallo_adaptador_red,
    [internet_lento, wifi_no_conecta]).

falla(driver_audio_corrupto,
    [sonido_no_funciona, sistema_congela]).

falla(fallo_teclado,
    [teclado_no_responde]).

falla(fallo_placa_madre,
    [no_enciende, pantalla_sin_imagen, reinicios_inesperados, se_apaga_solo, pantalla_azul]).

% ------------------------------------------------------------
%  HECHOS: Recomendaciones (10 recomendaciones)
% ------------------------------------------------------------

recomendacion(fallo_ram,
    'Ejecute memtest86+ para verificar los modulos de RAM. Limpie los contactos con alcohol isopropilico y reinstale los modulos. Si el problema persiste, reemplace los modulos de RAM defectuosos.').

recomendacion(fallo_disco_duro,
    'Ejecute CHKDSK /f /r desde CMD con privilegios de administrador. Realice una copia de seguridad inmediata. Considere reemplazar el disco duro si presenta sectores defectuosos persistentes.').

recomendacion(sobrecalentamiento_cpu,
    'Limpie los ventiladores y disipadores de polvo con aire comprimido. Aplique pasta termica nueva en la CPU. Verifique que los ventiladores esten funcionando correctamente y mejore la ventilacion del gabinete.').

recomendacion(fuente_poder_defectuosa,
    'Pruebe con un multimetro los voltajes de salida de la fuente. Verifique todas las conexiones de alimentacion. Reemplace la fuente de poder si los voltajes estan fuera de rango (+/- 5%).').

recomendacion(fallo_tarjeta_video,
    'Actualice o reinstale los drivers de video. Pruebe la tarjeta en otro slot PCIe. Verifique la alimentacion de la GPU. Si el problema persiste, la tarjeta puede requerir reemplazo.').

recomendacion(infeccion_malware,
    'Ejecute un analisis completo con Malwarebytes y Windows Defender en modo seguro. Elimine los programas sospechosos. Considere un formateo si la infeccion es severa y persistente.').

recomendacion(fallo_adaptador_red,
    'Actualice los drivers del adaptador de red. Ejecute el solucionador de problemas de red de Windows. Restablezca la configuracion TCP/IP con "netsh int ip reset". Considere usar un adaptador USB externo.').

recomendacion(driver_audio_corrupto,
    'Desinstale el driver de audio desde el Administrador de Dispositivos y reinicie. Windows reinstalara el driver automaticamente. Descargue el driver oficial del fabricante de la placa madre si el problema continua.').

recomendacion(fallo_teclado,
    'Limpie el teclado con aire comprimido. Pruebe el teclado en otro puerto USB o en otra PC. Verifique el controlador en el Administrador de Dispositivos. Reemplace el teclado si el hardware esta danado.').

recomendacion(fallo_placa_madre,
    'Inspeccione visualmente la placa madre buscando capacitores hinchados o quemados. Revise el POST y los beep codes. Pruebe con componentes minimos (1 RAM, sin tarjeta video discreta). Consulte a un tecnico especializado para reparacion o reemplazo.').

% ------------------------------------------------------------
%  AUXILIAR: Verifica si todos los elementos de Lista1
%            estan contenidos en Lista2
% ------------------------------------------------------------

subconjunto([], _).
subconjunto([H|T], Lista) :-
    member(H, Lista),
    subconjunto(T, Lista).

% ------------------------------------------------------------
%  AUXILIAR: Cuenta cuantos sintomas de una falla coinciden
%            con los sintomas del usuario
% ------------------------------------------------------------

contar_coincidencias([], _, 0).
contar_coincidencias([H|T], SintomasUsuario, Cuenta) :-
    (member(H, SintomasUsuario) ->
        contar_coincidencias(T, SintomasUsuario, CuentaResto),
        Cuenta is CuentaResto + 1
    ;
        contar_coincidencias(T, SintomasUsuario, Cuenta)
    ).

% ------------------------------------------------------------
%  AUXILIAR: Encuentra la falla con mas coincidencias
%            usando la estrategia de mejor ajuste
% ------------------------------------------------------------

mejor_falla(SintomasUsuario, MejorFalla, MaxCoincidencias) :-
    findall(Coincidencias-Nombre,
        (falla(Nombre, SintomasFalla),
         contar_coincidencias(SintomasFalla, SintomasUsuario, Coincidencias),
         Coincidencias > 0),
        Pares),
    Pares \= [],
    max_member(MaxCoincidencias-MejorFalla, Pares).

% ------------------------------------------------------------
%  REGLA PRINCIPAL: diagnosticar(+SintomasUsuario, -Falla, -Recomendacion)
%
%  Estrategia:
%  1. Busca si existe falla cuyos sintomas son subconjunto exacto.
%  2. Si no, usa mejor ajuste (mayor numero de coincidencias).
%  3. Fallback: falla con mensaje de error si no hay coincidencias.
% ------------------------------------------------------------

diagnosticar(SintomasUsuario, Falla, Recomendacion) :-
    falla(Falla, SintomasFalla),
    subconjunto(SintomasFalla, SintomasUsuario),
    recomendacion(Falla, Recomendacion),
    !.

diagnosticar(SintomasUsuario, Falla, Recomendacion) :-
    mejor_falla(SintomasUsuario, Falla, _),
    recomendacion(Falla, Recomendacion),
    !.

diagnosticar(_, sin_diagnostico,
    'No se encontro una falla especifica con los sintomas proporcionados. Por favor proporcione mas sintomas o consulte con un tecnico especializado.').

% ------------------------------------------------------------
%  UTILIDAD: Listar todos los diagnosticos posibles
%            para un conjunto de sintomas
% ------------------------------------------------------------

todos_diagnosticos(SintomasUsuario, Resultados) :-
    findall(Falla-Recomendacion,
        (falla(Falla, SintomasFalla),
         contar_coincidencias(SintomasFalla, SintomasUsuario, C),
         C > 0,
         recomendacion(Falla, Recomendacion)),
        Resultados).
