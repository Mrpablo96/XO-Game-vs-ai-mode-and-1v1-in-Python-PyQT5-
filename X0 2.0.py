import sys
import random
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QGridLayout, QStackedWidget
from PyQt5.QtCore import Qt, QTimer


class XOGame(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("XO Game")
        self.setFixedSize(400, 400)
        self.setStyleSheet("background-color: #f0f7ff;")
        #-------------GAME VERIABELS---------------------
        #to control the game and avoid bugs we have create veriabels
        #to end the game
        #to end ai turn
        #to active ai
        #to know ai level
        self.game_over = False
        self.ai_mode = False
        self.ai_playing = False
        self.ai_level = None
        self.language = "en"
        self.current_player_status = "X"

        # STACK SCREENS
        self.stack = QStackedWidget(self)
        self.ai_level_page = self.ai_level_screen()
        self.start_screen_page = self.start_screen()
        self.game_screen_page = self.game_screen()
        self.stack.addWidget(self.ai_level_page)
        self.stack.addWidget(self.start_screen_page)
        self.stack.addWidget(self.game_screen_page)

        vbox = QVBoxLayout()
        vbox.addWidget(self.stack)
        self.setLayout(vbox)
        self.stack.setCurrentWidget(self.start_screen_page)

    # -------------------- SCREENS --------------------
    def start_screen(self):
        widget = QWidget()
        self.title = QLabel("XO Game")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet(self.label_css())

        self.start_button = QPushButton("Start")
        self.start_button.setStyleSheet(self.button_css())
        self.Ai_mode_button = QPushButton("Play against AI")
        self.Ai_mode_button.setStyleSheet(self.button_css())
        self.change_language_button = QPushButton("Change Language")
        self.change_language_button.setStyleSheet(self.change_language_button_css())

        layout = QVBoxLayout()
        layout.addWidget(self.title)
        layout.addWidget(self.start_button)
        layout.addWidget(self.Ai_mode_button)
        layout.addWidget(self.change_language_button)
        widget.setLayout(layout)

        #---------main buttons functions-------------------
        self.start_button.clicked.connect(self.start_game) #start game function can set the current stack
        self.Ai_mode_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.ai_level_page)) #we have to create small function to set the current page to be ai level screen
        self.change_language_button.clicked.connect(self.change_language_function) #change language is just a function

        return widget

    def ai_level_screen(self):
        widget = QWidget()
        self.diffculty_label = QLabel("Choose Difficulty" if self.language == "en" else "مستوى الصعوبة")
        self.diffculty_label.setAlignment(Qt.AlignCenter)
        self.diffculty_label.setStyleSheet(self.label_css())

        self.easy = QPushButton()
        if self.language == "en":
            self.easy.setText("Easy")
        else:
            self.easy.setText("سهل")
        self.medium = QPushButton()
        if self.language == "en":
            self.medium.setText("medium")
        else:
            self.medium.setText("متوسط")
        self.hard = QPushButton()
        if self.language == "en":
            self.hard.setText("hard")
        else:
            self.hard.setText("صعب")
        for btn in [self.easy, self.medium, self.hard]:
            btn.setStyleSheet(self.button_css())
        #---------------FUNCTIONS OF BUTTONS-----------------
        self.easy.clicked.connect(lambda: self.start_ai_game("easy"))
        self.medium.clicked.connect(lambda: self.start_ai_game("medium"))
        self.hard.clicked.connect(lambda: self.start_ai_game("hard"))

        layout = QVBoxLayout()
        layout.addWidget(self.diffculty_label)
        layout.addWidget(self.easy)
        layout.addWidget(self.medium)
        layout.addWidget(self.hard)
        widget.setLayout(layout)
        return widget

    def game_screen(self):
        widget = QWidget()
        self.status = QLabel("X Turn")
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setStyleSheet(self.label_css())

        self.buttons = []
        layout = QVBoxLayout()
        layout.addWidget(self.status)
        #we have to create the buttons in 3*3 matrix
        #first create grid layout
        grid = QGridLayout()
        #then iterate rows in range 3
        for row in range(3):
            for col in range(3):
                button = QPushButton("")
                button.setStyleSheet(self.button_css())
                button.clicked.connect(lambda _, b=button: self.GamePlay(b)) #we use lambda function to create mini function to send the buttopn to the gameplay function and call it when we click in any button
                self.buttons.append(button)
                grid.addWidget(button , row, col)
        layout.addLayout(grid)
        widget.setLayout(layout)

        #then iterate columns in range 3
        #then create each button
        #then set the css and function
        #then add each button to buttons list
        #this is wont work , we have to add each rows and columns and buttons to grid layout ]
        #then add the grid layout to the main layout
        #then set the main layout

        return widget

    # -------------------- GAME LOGIC --------------------
    def GamePlay(self, button): #control the player turn and ai turn and do nothing in case if the game is over or the buttons is full or the ai turn is on
        #first we have to create if statment
        #to check if the game is over or the buttons is full or the ai mode is on or the second player is O
        #------------------------check if the game if over or the turn is for O---------------------------------
        if self.game_over or button.text() !="" or self.ai_mode and self.current_player_status == "O":
            return
        #------------------player move-------------------------
        button.setText(self.current_player_status)
        #-------------check winner----------------------
        winner = self.check_winner()
        if winner:
            self.end_game(winner)
            return #means dont do the next step
        #-----------check draw---------------------
        if all(button.text() !="" for button in self.buttons):
            self.end_game("Draw")
            return #dont do the next step
        #--------------ai turn and 2nd player turn--------------------
        #ai turn:
        if self.ai_mode:
            self.current_player_status = "O"
            if self.language == "en":
                self.status.setText(f"{self.current_player_status} Turn")
            else:
                self.status.setText(f"{self.current_player_status} دور ")
            if self.ai_playing == False:
                self.ai_playing = True
                self.disable_buttons()
                QTimer.singleShot(500, self.ai_turn)
        #2end player turn (normal player)
        else:
            if self.current_player_status == "X":
                self.current_player_status = "O"
            else:
                self.current_player_status = "X"
            if self.language == "en":
                self.status.setText(f"{self.current_player_status} Turn")
            else:
                self.status.setText(f"{self.current_player_status} دور ")
    def ai_turn(self):#control the ai turn depending on the ai level
        #----------------prevent ai from playing while the game is over-----------
        if self.game_over:
            self.ai_playing = False
            return
        #---------------teach the ai the levels---------------------------------
        if self.ai_level == "easy":
            self.random_ai()
            print("easy level activated ")
        elif self.ai_level == "medium":
            if random.random() < 0.5:
                self.random_ai()
            else:
                self.smart_ai()
            print("medium mode activated")
        elif self.ai_level == "hard":
            self.best_move()
            print("hard mode activated")
        #--------------know the player turn and enable buttons for the player------------
        for button in self.buttons:
            button.setEnabled(True)
        self.current_player_status = "X"
        if self.language == "en":
            self.status.setText(f"{self.current_player_status} Turn")
        else:
            self.status.setText(f"{self.current_player_status} دور ")
        self.ai_playing = False
    def ai_move(self, button): #ai move and rules
        #-------------prevent the ai of playing while the game is over---------------
        if self.game_over or button.text() !="":
            return #dont play or win
        #------------------ai play----------------------------------
        button.setText("O")
        #------------------ai win----------------------------------
        winner = self.check_winner()
        if winner:
            self.end_game(winner)
            return #end the game
        #---------------------ai draw-------------------------------
        if all(button.text() !="" for button in self.buttons):
            self.end_game("Draw")
            return
    def random_ai(self):#for easy diffculty
        #--------------create empty memory---------------
        memory = []
        #----------add empty buttons in memory------
        for button in self.buttons:
            if button.text() == "":
                memory.append(button)
        #----------pick random buttons----------
        if memory != "":
            choice = random.choice(memory)
            self.ai_move(choice)
        #-----------send the button to ai_move-------
    def smart_ai(self):#for the hard and meduim
        #------------simulate if the button give the ai the win----------------
        for button in self.buttons:
            if button.text() == "":
                button.setText("O")
                if self.check_winner() == "O":
                    button.setText("")
                    self.ai_move(button)
                    return #dont do the next step
                button.setText("")
        #-----------simulate if player click button give him the win-----------
        for button in self.buttons:
            if button.text() == "":
                button.setText("X")
                if self.check_winner() == "X":
                    button.setText("")
                    self.ai_move(button)
                    return
                button.setText("")
        #----------simulate the random (in the beggining in normal case)---------
        self.random_ai()

    def best_move(self):#for the hard mode
        self.smart_ai()

    def check_winner(self):#to check the winner one of the most important function for game logic
        #------------XO matrix--------------------
        pattern = [[0,1,2],
                   [3,4,5],
                   [6,7,8],
                   [0,3,6],
                   [1,4,7],
                   [2,5,8],
                   [0,4,8],
                   [2,4,6],]
        #-----------check if the three index is the same-----------
        for a, b, c in pattern:
            if self.buttons[a].text() == self.buttons[b].text() == self.buttons[c].text() !="": #because if they are empty python consider it auto win
                return self.buttons[a].text() #means all the text return it to check the winner later
        return None

    def end_game(self, winner):
        #-------------disable buttons-------------
        self.disable_buttons()
        #---------------end the game--------------
        self.game_over = True
        #--------------announce Draw--------------
        if winner == "Draw":
            self.status.setText("Draw" if self.language == "en" else "تعادل")
            print("draw")
        #-------------announce win------------------
        else:
            if self.language == "en":
                self.status.setText(f"{winner} win !")
                print("win")
            else:
                self.status.setText(f"{winner} فائز!")
                print("win")
        #-------------reset the game-------------
        QTimer.singleShot(2000, self.reset)
    def disable_buttons(self): #to disable buttons after the game is over
        for button in self.buttons:
            button.setDisabled(True)
    def reset(self): #to reset the game after the game is over
        #------------clear buttons-------------------
        for button in self.buttons:
            # ------------enable buttons-------------------
            button.setDisabled(False)
            button.setText("")
        print("button reset")
        #------------set default status--------------
        self.current_player_status = "X"
        if self.language == "en":
            self.status.setText(f"{self.current_player_status} Turn")
        else:
            self.status.setText(f"{self.current_player_status} دور ")
        print("status reset")
        #-----------start the game--------------------
        self.game_over = False
        print("game start")
        #-------------prevent ai from playing-------------
        self.ai_playing = False
        print("ai currently not playing")
    # -------------------- LANGUAGE --------------------
    def change_language_function(self):
        self.language = "ar" if self.language == "en" else "en"
        if self.language == "en":
            self.title.setText("XO Game")
            self.start_button.setText("Start")
            self.Ai_mode_button.setText("Play against AI")
            self.change_language_button.setText("Change Language")
            self.status.setText(f"{self.current_player_status} Turn")
            self.diffculty_label.setText("choose difficulty")
            self.easy.setText("easy")
            self.medium.setText("medium")
            self.hard.setText("hard")

        else:
            self.title.setText("لعبة XO")
            self.start_button.setText("ابدأ اللعبة")
            self.Ai_mode_button.setText("العب ضد الكمبيوتر")
            self.change_language_button.setText("تغيير اللغة")
            self.status.setText(f"دور {self.current_player_status}")
            self.diffculty_label.setText("مستوى الصعوبة:")
            self.easy.setText("سهل")
            self.medium.setText("متوسط")
            self.hard.setText("صعب")

    # -------------------- UI STYLES --------------------
    def label_css(self):
        return """
        QLabel {
            color: black;
            font-size: 40px;
            font-family: Dubai;
        }"""

    def button_css(self):
        return """
        QPushButton {
            color: white;
            font-size: 20px;
            font-family: Dubai;
            background-color: #3aa7b5;
            border-radius: 20px;
            min-height: 50px;
        }
        QPushButton:hover {
            background-color: #167f8c;
        }"""

    def change_language_button_css(self):
        return """
        QPushButton {
            color: white;
            font-size: 20px;
            font-family: Dubai;
            background-color: #252729;
            border-radius: 20px;
            min-height: 50px;
        }
        QPushButton:hover {
            background-color: #515559;
        }"""

    # -------------------- GAME START --------------------
    def start_game(self): #this is responsable to start the normal game
        print("clicked")
        #--------disable ai mode--------
        self.ai_mode = False
        #-------set the current page to be game screen-----------
        self.stack.setCurrentWidget(self.game_screen_page)
        print("game screen appear")

    def start_ai_game(self, level):
        print("clicked")
        #to start ai game we need to reset for clean enter ,then enable the ai mode , define the ai level , then set the current page to be game_screen_page
        #------clean enter-------
        self.reset()
        #------ai mode on--------
        self.ai_mode = True
        #-----define ai level-----
        self.ai_level = level
        #------set the page to be game page
        self.stack.setCurrentWidget(self.game_screen_page)
        print("game screen appear (ai mode)")

# -------------------- RUN --------------------
if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = XOGame()
    window.show()
    sys.exit(app.exec_())
