#Nickan Safi 11/6/2026
#Added comparison operators between results

#Jack Larson 11/5/2026
#Stores information regarding the result of the game,
#to be returned by a minigame upon completion.
class GameResult:
    #Jack Larson 11/5/2026
    def __init__(self, completed=False, progress=0.0, score=0, time=0.0, tied=False):
        self.completed = completed
        self.progress = progress
        self.score = score
        self.time = time
        #Jack Larson 12/4/2026
        #fix ties randomly picking a winner based on time
        self.tied = tied

    #Joshua - 11/19/2026
    #Created less than which is what handle uses to compare results

    def __lt__(self, other):
        if not isinstance(other, GameResult):
            return NotImplemented

        #Jack Larson 12/4/2026
        #fix ties randomly picking a winner based on time
        if self.tied:
            return False
        
        # An incomplete game is worse than a completed game.
        if self.completed != other.completed:
            return not self.completed

        # Higher scores are better.
        if self.score != other.score:
            return self.score < other.score

        # More progress is better.
        if self.progress != other.progress:
            return self.progress < other.progress

        # Less time is better.
        return self.time > other.time
    
    def __le__(self,other):
        print("lequal used on results, dangerous comparison")

        #Nickan Safi 11/6/2026
        return self < other or self == other
    
    def __eq__(self,other):
        #joshua - 11/19/2026
        #Type handling 
        if not isinstance(other, GameResult):
            return NotImplemented

        #Jack Larson 12/4/2026
        #fix ties randomly picking a winner based on time
        if self.tied:
            return True

        #Nickan Safi 11/6/2026
        return self.completed == other.completed and self.score == other.score and self.progress == other.progress and self.time == other.time