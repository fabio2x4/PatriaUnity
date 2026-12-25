using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text.Json;
using PMGuanabo2x4.Services;

namespace PMGuanabo2x4
{
    /// <summary>Every line the player reads in the menus, English beside Spanish; what is said in the world itself lives in the JSON.</summary>
    public static class Strings
    {
        public const string English = "en";
        public const string Spanish = "es";

        public const string GameName = "PATRIA";

        private static bool spanish;

        /// <summary>The language in force, "en" or "es".</summary>
        public static string Language
        {
            get { return spanish ? Spanish : English; }
        }

        /// <summary>Takes "en" or "es"; anything else, or nothing, means English.</summary>
        public static void Use(string language)
        {
            spanish = language == Spanish;
        }

        /// <summary>What a player who has not chosen gets: Spanish on a Spanish system, English anywhere else.</summary>
        public static string SystemLanguage
        {
            get { return CultureInfo.CurrentUICulture.TwoLetterISOLanguageName == Spanish ? Spanish : English; }
        }

        private static string Pick(string english, string spanishText)
        {
            return spanish ? spanishText : english;
        }

        private static Dictionary<string, string> world;
        private static readonly HashSet<string> untranslated = new HashSet<string>();

        /// <summary>A line of the world, written in Spanish in the JSON: itself in Spanish, its entry in English.json in English, itself again when it has none.</summary>
        public static string World(string line)
        {
            if (spanish || string.IsNullOrWhiteSpace(line))
            {
                return line;
            }

            world ??= ReadWorld();

            if (world.TryGetValue(line, out string english))
            {
                return english;
            }

            if (untranslated.Add(line))
            {
                Game2x4.Trace?.WriteLine("    no English: " + line);
            }

            return line;
        }

        private static Dictionary<string, string> ReadWorld()
        {
            var lines = new Dictionary<string, string>();

            try
            {
                using JsonDocument file = JsonDocument.Parse(ContentPaths.ReadText("English.json"));

                foreach (JsonProperty entry in file.RootElement.GetProperty("Lines").EnumerateObject())
                {
                    lines[entry.Name] = entry.Value.GetString();
                }
            }
            catch (Exception e)
            {
                Game2x4.Trace?.WriteLine("    English.json unreadable, the world stays in Spanish: " + e.Message);
            }

            return lines;
        }

        public static string Continue => Pick("CONTINUE", "CONTINUAR");
        public static string NewGame => Pick("NEW GAME", "NUEVA PARTIDA");
        public static string Controls => Pick("CONTROLS", "CONTROLES");
        public static string Quit => Pick("QUIT", "SALIR");

        public static string Options => Pick("OPTIONS", "OPCIONES");
        public static string Music => Pick("MUSIC", "MÚSICA");
        public static string Effects => Pick("EFFECTS", "EFECTOS");
        public static string FullScreen => Pick("FULL SCREEN", "PANTALLA COMPLETA");
        public static string LanguageLabel => Pick("LANGUAGE", "IDIOMA");
        public static string LanguageName => Pick("ENGLISH", "ESPAÑOL");
        public static string OptionsBack => Pick("BACK", "VOLVER");
        public static string On => Pick("ON", "SÍ");
        public static string Off => Pick("OFF", "NO");

        public static string Resume => Pick("RESUME", "SEGUIR");
        public static string RestartFromCheckpoint => Pick("RESTART FROM CHECKPOINT", "VOLVER AL ÚLTIMO PUNTO");
        public static string BackToTitle => Pick("BACK TO TITLE", "VOLVER AL INICIO");
        public static string QuitGame => Pick("QUIT GAME", "SALIR DEL JUEGO");

        public static string Chapters => Pick("CHAPTERS", "CAPÍTULOS");
        public static string Map => Pick("MAP", "MAPA");
        public static string ChapterLabel => Pick("CHAPTER", "CAPÍTULO");
        public static string NotYetBuilt => Pick("NOT YET BUILT", "AÚN SIN CONSTRUIR");
        public static string Finished => Pick("FINISHED", "TERMINADO");
        public static string TropicOfCancer => Pick("TROPIC OF CANCER", "TRÓPICO DE CÁNCER");
        public static string MapHints => Pick("LEFT / RIGHT  CHOOSE CHAPTER      ESC  BACK", "IZQ. / DER.  ELEGIR CAPÍTULO    ESC  VOLVER");
        public static string MapHintsPlay => Pick("LEFT / RIGHT  CHOOSE CHAPTER      ENTER  PLAY      ESC  BACK", "IZQ. / DER.  ELEGIR CAPÍTULO    ENTER  JUGAR    ESC  VOLVER");

        public static string MapHintsPad => Pick("LEFT / RIGHT  CHOOSE CHAPTER      B  BACK", "IZQ. / DER.  ELEGIR CAPÍTULO    B  VOLVER");
        public static string MapHintsPlayPad => Pick("LEFT / RIGHT  CHOOSE CHAPTER      A  PLAY      B  BACK", "IZQ. / DER.  ELEGIR CAPÍTULO    A  JUGAR    B  VOLVER");

        public static string Credits => Pick("CREDITS", "CRÉDITOS");
        public static string CreditsHint => Pick("HOLD ENTER  FASTER      ESC  SKIP", "MANTÉN ENTER  MÁS RÁPIDO      ESC  SALTAR");
        public static string CreditsSkipAgain => Pick("ESC AGAIN TO SKIP", "ESC OTRA VEZ PARA SALTAR");
        public static string CreditsHintPad => Pick("HOLD A  FASTER      B  SKIP", "MANTÉN A  MÁS RÁPIDO      B  SALTAR");
        public static string CreditsSkipAgainPad => Pick("B AGAIN TO SKIP", "B OTRA VEZ PARA SALTAR");

        public static string ControlsTitle => Pick("CONTROLS", "CONTROLES");
        public static string ControlsBack => Pick("ESC  /  ENTER   BACK", "ESC  /  ENTER   VOLVER");
        public static string ControlsBackPad => Pick("B  /  A   BACK", "B  /  A   VOLVER");

        public static string Backpack => "JOLONGO";
        public static string Pages => Pick("PAGES", "PÁGINAS");
        public static string BackpackEmpty => Pick("NOTHING CARRIED YET", "AÚN NO LLEVA NADA");

        /// <summary>The jolongo's second leaf: what was told on the road (narration, never shown in play).</summary>
        public static string Log => Pick("LOG", "BITÁCORA");
        public static string LogEmpty => Pick("NOTHING NOTED YET", "AÚN NO HAY NOTAS");
        public static string LogTurn => Pick("<  >   TURN THE LEAF", "<  >   PASAR LA HOJA");
        public static string LogScroll => Pick("<  >   TURN THE LEAF      UP / DOWN   READ BACK", "<  >   PASAR LA HOJA      ARRIBA / ABAJO   LEER ATRÁS");

        //--- The pause book (Game2x4.Book.cs): three tabs, the status leaf holding the log.
        public static string TabStatus => Pick("STATUS", "ESTADO");
        public static string TabInventory => Pick("INVENTORY", "JOLONGO");
        public static string TabMap => Pick("MAP", "MAPA");
        public static string BookTabs => Pick("LEFT / RIGHT   CHANGE TAB", "IZQ. / DER.   CAMBIAR PESTAÑA");
        public static string BookClose => Pick("ESC  CLOSE", "ESC  CERRAR");
        public static string BookClosePad => Pick("B  CLOSE", "B  CERRAR");
        public static string LogReadBack => Pick("UP / DOWN   READ BACK", "ARRIBA / ABAJO   LEER ATRÁS");

        public static string Life => Pick("LIFE", "VIDA");
        public static string Weapon => Pick("WEAPON", "ARMA");
        public static string Ammo => Pick("TO THROW", "PARA TIRAR");
        public static string InHand => Pick("IN HAND", "EN LA MANO");
        public static string Nothing => Pick("nothing", "nada");
        public static string Fists => Pick("BARE HANDS", "LAS MANOS");
        public static string MacheteName => Pick("MACHETE", "MACHETE");
        public static string StickName => Pick("GUÁSIMA STICK", "PALO DE GUÁSIMA");
        public static string RevolverName => Pick("REVOLVER", "REVÓLVER");
        public static string Stones => Pick("Stones", "Piedras");
        public static string Leaves => Pick("Armfuls of leaves", "Brazadas de hojas");
        public static string Gathered => Pick("Things gathered", "Cosas recogidas");
        public static string ChaptersDone => Pick("CHAPTERS FINISHED", "CAPÍTULOS TERMINADOS");

        /// <summary>What he holds in his hand, by HeldModel Id.</summary>
        public static string HeldName(string id)
        {
            switch (id)
            {
                case "stone": return Pick("a stone", "una piedra");
                case "orange": return Pick("a bitter orange", "una naranja agria");
                case "mango": return Pick("a mango", "un mango");
                case "fire": return Pick("a lit torch", "una antorcha encendida");
                case "torch": return Pick("a torch", "una antorcha");
                case "leaves": return Pick("an armful of leaves", "una brazada de hojas");
                default: return id;
            }
        }

        //--- The diary on the map: a chapter's pages, read where they were found.
        public static string DiaryPages => Pick("DIARY PAGES", "PÁGINAS DEL DIARIO");
        public static string PageMissing => Pick("a page not found yet", "una página aún sin encontrar");
        public static string NoPagesHere => Pick("NO DIARY PAGES HERE", "AQUÍ NO HAY PÁGINAS");
        public static string NothingReached => Pick("NO CHAPTER REACHED YET", "AÚN NO SE HA LLEGADO A NINGUNO");
        public static string MapHintReadPages => Pick("READ PAGES", "LEER PÁGINAS");
        public static string MapChoose => Pick("UP / DOWN   CHOOSE CHAPTER", "ARRIBA / ABAJO   ELEGIR CAPÍTULO");
        public static string PagesScroll => Pick("UP / DOWN  SCROLL", "ARRIBA / ABAJO  LEER");
        public static string PagesClose => Pick("ESC  BACK", "ESC  VOLVER");
        public static string PagesClosePad => Pick("B  BACK", "B  VOLVER");

        //--- A new game over a journey already walked.
        public static string NewGameAsk => Pick("START A NEW GAME?", "¿EMPEZAR UNA PARTIDA NUEVA?");
        public static string NewGameWarn => Pick("Your saved progress will be lost.", "Se perderá el progreso guardado.");
        public static string NewGameYesNo => Pick("ENTER  YES      ESC  NO", "ENTER  SÍ      ESC  NO");
        public static string NewGameYesNoPad => Pick("A  YES      B  NO", "A  SÍ      B  NO");

        public static string KeySpace => Pick("Space", "Espacio");

        /// <summary>The word a button prompt puts beside the button, by the English key a use spot names (Prompt.cs); an unknown key is "use".</summary>
        public static string Verb(string key)
        {
            switch (key)
            {
                case "open": return Pick("Open", "Abrir");
                case "pull": return Pick("Pull", "Tirar");
                case "untie": return Pick("Untie", "Desatar");
                case "pry": return Pick("Pry", "Hacer palanca");
                case "cut": return Pick("Cut", "Cortar");
                case "board": return Pick("Board", "Embarcar");
                case "sail": return Pick("Set sail", "Zarpar");
                case "enter": return Pick("Go in", "Entrar");
                case "sleep": return Pick("Sleep", "Dormir");
                case "light": return Pick("Light", "Encender");
                case "take": return Pick("Take", "Tomar");
                case "knock": return Pick("Knock", "Tocar");
                case "hoist": return Pick("Hoist", "Izar");
                case "turn": return Pick("Turn over", "Voltear");
                case "offer": return Pick("Lay the flowers", "Dejar las flores");
                case "tip": return Pick("Tip", "Volcar");
                case "write": return Pick("Write", "Escribir");
                case "sit": return Pick("Sit down", "Sentarse");
                case "roast": return Pick("Roast", "Asar");
                case "mount": return Pick("Mount", "Montar");
                case "salute": return Pick("Salute", "Saludar");
                default: return Pick("Use", "Usar");
            }
        }


        /// <summary>The controls page, three to a row: the keys, the pad, what it does. A row with one side empty shows only for the other device.</summary>
        public static string[] ControlRows
        {
            get { return spanish ? ControlRowsSpanish : ControlRowsEnglish; }
        }

        private static readonly string[] ControlRowsEnglish =
        {
            "ARROWS + SHIFT", "FULL STICK  /  D-PAD + RT", "RUN",
            "ARROWS", "STICK  /  D-PAD", "WALK",
            "SPACE / ARROW UP", "A", "JUMP, HOLD FOR HIGHER",
            "ARROW UP / DOWN", "UP / DOWN", "CLIMB",
            "ARROW DOWN  (HOLD)", "DOWN  (HOLD)", "CROUCH",
            "ARROW DOWN + ARROWS", "DOWN + LEFT / RIGHT", "CRAWL",
            "ARROW DOWN + SPACE", "DOWN + A", "DROP THROUGH A LEDGE",
            "WALK INTO IT", "WALK INTO IT", "PUSH",
            "A  (HOLD)", "X / RB  (HOLD)", "GRAB, BACK AWAY TO PULL",
            "A", "X / RB", "USE: LEVER, GATE, DOOR",
            "Z", "", "PITCH FIRE",
            "X", "", "MACHETE: DRAW, CUT",
            "S", "B", "KICK",
            "F", "Y", "PUNCH",
            "A  AT STONES", "X / RB  AT STONES", "PICK UP A STONE",
            "D  (HOLD, LET GO)", "LB  (HOLD, LET GO)", "THROW IT, HOLD LONGER FOR FARTHER",
            "Q", "VIEW / CREATE / -", "LIFE AND WHAT HE CARRIES",
            "ESC", "START", "PAUSE",
            "F4", "", "COLOR TEMPERATURE",
            "F1  /  F2  /  F3", "", "WINDOW SIZE",
            "F11  /  ALT + ENTER", "", "FULL SCREEN",
        };

        //--- Row for row with the English table: the page hides rows by position.
        private static readonly string[] ControlRowsSpanish =
        {
            "FLECHAS + SHIFT", "STICK A FONDO  /  CRUCETA + RT", "CORRER",
            "FLECHAS", "STICK  /  CRUCETA", "CAMINAR",
            "ESPACIO / FLECHA ARRIBA", "A", "SALTAR, MANTENER PARA MÁS ALTO",
            "FLECHA ARRIBA / ABAJO", "ARRIBA / ABAJO", "TREPAR",
            "FLECHA ABAJO  (MANTENER)", "ABAJO  (MANTENER)", "AGACHARSE",
            "FLECHA ABAJO + FLECHAS", "ABAJO + IZQUIERDA / DERECHA", "GATEAR",
            "FLECHA ABAJO + ESPACIO", "ABAJO + A", "DEJARSE CAER DE UNA CORNISA",
            "CAMINAR CONTRA ELLO", "CAMINAR CONTRA ELLO", "EMPUJAR",
            "A  (MANTENER)", "X / RB  (MANTENER)", "AGARRAR, RETROCEDER PARA TIRAR",
            "A", "X / RB", "USAR: PALANCA, PORTÓN, PUERTA",
            "Z", "", "LANZAR FUEGO",
            "X", "", "MACHETE: DESENVAINAR, CORTAR",
            "S", "B", "PATADA",
            "F", "Y", "PUÑETAZO",
            "A  JUNTO A PIEDRAS", "X / RB  JUNTO A PIEDRAS", "RECOGER UNA PIEDRA",
            "D  (MANTENER, SOLTAR)", "LB  (MANTENER, SOLTAR)", "LANZARLA, MÁS TIEMPO PARA MÁS LEJOS",
            "Q", "VIEW / CREATE / -", "VIDA Y LO QUE LLEVA",
            "ESC", "START", "PAUSA",
            "F4", "", "TEMPERATURA DE COLOR",
            "F1  /  F2  /  F3", "", "TAMAÑO DE VENTANA",
            "F11  /  ALT + ENTER", "", "PANTALLA COMPLETA",
        };
    }
}
