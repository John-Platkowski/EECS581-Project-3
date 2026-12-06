# ============================================================
# Program: Game Result
# Description:
#   Implements the GameResult class, which stores the outcome
#   of a minigame for one player: whether it was completed,
#   the progress made, the score, the time taken, and whether
#   the round was tied. A result is returned by a minigame
#   upon completion, and results are compared to determine
#   which player won the round.
#
# Programmer: Jack Larson
# Date Created: 11/5/2026
# Last Revised: 12/4/2026
#
# Revisions:
#   11/5/2026  - Created the GameResult class with completion,
#                progress, score, and time values.
#   11/6/2026  - Added comparison operators between results.
#   11/8/2026  - Fixed a syntax error in the result comparison.
#   11/19/2026 - Reworked comparisons to rank results by
#                completion, score, progress, and time, and
#                added type checking.
#   12/4/2026  - Added tied results so ties are no longer
#                decided by time.
#
# Preconditions:
#   - Completed and tied must be boolean values.
#   - Progress, score, and time must be numeric values.
#   - Results must only be compared with other GameResult
#     objects.
#
# Postconditions:
#   - The result stores the outcome of a minigame.
#   - Results are ranked by completion first, then higher
#     score, then more progress, then less time.
#   - Tied results compare as equal so neither player wins
#     the round.
#
# Errors:
#   - Ordering comparisons with objects that are not
#     GameResults raise a TypeError, and equality checks with
#     them return False.
#   - Ties are only checked on the left-hand result, so both
#     results must be marked as tied for comparisons to agree.
#   - The <= operator prints a warning because it is not a
#     reliable comparison.
#
# Major Blocks:
#   - Initialization: Stores completion, progress, score, time,
#     and tie values.
#   - Less Than Comparison: Ranks two results by completion,
#     score, progress, and time.
#   - Less Than or Equal Comparison: Combines the less than
#     and equality comparisons.
#   - Equality Comparison: Checks whether two results are tied
#     or identical.
# ============================================================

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