

:- use_module(library(lists)).

:- dynamic sintoma/1.
:- dynamic falla/2.
:- dynamic recomendacion/2.
:- dynamic regla_usuario/3.

:- discontiguous sintoma/1.
:- discontiguous falla/2.
:- discontiguous recomendacion/2.
:- discontiguous regla_usuario/3.

regla_usuario(dummy_regla, [], 'No recomendacion').

%  HECHOS: Sintomas (15 sintomas comunes de PC)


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


%  HECHOS: Fallas diagnosticables (10 fallas)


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


%  HECHOS: Recomendaciones (10 recomendaciones)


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


%  AUXILIAR: Verifica si todos los elementos de Lista1


subconjunto([], _).
subconjunto([H|T], Lista) :-
    member(H, Lista),
    subconjunto(T, Lista).


%  AUXILIAR: Cuenta cuantos sintomas de una falla coinciden


contar_coincidencias([], _, 0).
contar_coincidencias([H|T], SintomasUsuario, Cuenta) :-
    (member(H, SintomasUsuario) ->
        contar_coincidencias(T, SintomasUsuario, CuentaResto),
        Cuenta is CuentaResto + 1
    ;
        contar_coincidencias(T, SintomasUsuario, Cuenta)
    ).


%  AUXILIAR: Encuentra la falla con mas coincidencias


mejor_falla(SintomasUsuario, MejorFalla, MaxCoincidencias) :-
    findall(Coincidencias-Nombre,
        (falla(Nombre, SintomasFalla),
         contar_coincidencias(SintomasFalla, SintomasUsuario, Coincidencias),
         Coincidencias > 0),
        Pares),
    Pares \= [],
    max_member(MaxCoincidencias-MejorFalla, Pares).


% ------------------------------------------------------------
%  REGLAS DE INFERENCIA AUXILIARES 
% ------------------------------------------------------------

% R1: Verificar si un síntoma está registrado
es_sintoma_valido(S) :- sintoma(S).

% R2: Verificar si una falla está registrada
es_falla_valida(F) :- falla(F, _).

% R3: Consultar los síntomas asociados a una falla
falla_sintomas(Falla, Sintomas) :- falla(Falla, Sintomas).

% R4: Determinar si una falla es crítica (tiene 4 o más síntomas asociados)
falla_critica(Falla) :- 
    falla(Falla, Sintomas), 
    length(Sintomas, Len), 
    Len >= 4.

% R5: Obtener la cantidad de síntomas de una falla
sintomas_de_falla_cant(Falla, Cantidad) :- 
    falla(Falla, Sintomas), 
    length(Sintomas, Cantidad).

% R6: Diagnósticos alternativos (que coinciden en al menos un síntoma)
diagnostico_alternativo(SintomasUsuario, Falla, Recomendacion) :-
    todos_diagnosticos(SintomasUsuario, Resultados),
    member(Falla-Recomendacion, Resultados).

% ------------------------------------------------------------
%  REGLA PRINCIPAL: diagnosticar(+SintomasUsuario, -Falla, -Recomendacion)
% ------------------------------------------------------------

diagnosticar(SintomasUsuario, Falla, Recomendacion) :-
    regla_usuario(Falla, SintomasFalla, Recomendacion),
    subconjunto(SintomasFalla, SintomasUsuario),
    Falla \= dummy_regla,
    !.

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




todos_diagnosticos(SintomasUsuario, Resultados) :-
    findall(Falla-Recomendacion,
        (falla(Falla, SintomasFalla),
         contar_coincidencias(SintomasFalla, SintomasUsuario, C),
         C > 0,
         recomendacion(Falla, Recomendacion)),
        Resultados).

sintoma(bateria_no_carga).

falla(bateria_desgastada, [bateria_no_carga,se_apaga_solo]).
recomendacion(bateria_desgastada, 'Reemplace la bateria por una original y verifique el estado del cargador.').

sintoma(dolor_de_cabeza).





falla(mala_alimentacion, [dolor_de_cabeza]).
recomendacion(mala_alimentacion, 'Coma bien , y tambien el ejercicios es importante').









sintoma(coldplay_v2).





falla(sindrome_de_sparks, [coldplay_v2]).
recomendacion(sindrome_de_sparks, 'Se recomienda tocar 1 hora la guitarra :)').



regla_usuario(regla_test, [coldplay_v2,dolor_de_cabeza], 'FUNCIONO EL CORTE').
