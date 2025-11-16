
def Regex_Operator(Unit):                    # implements other operators
    Arr_Oper = {'*','+', '?', '^', '$', '?', '.', '[', ']'}
    if Unit in Arr_Oper:
        return True
    else:
        return False

def Regex_Escape_Term(term):
    return Regex_Escape(term[0])

def Regex_Unit(Unit):
    return Regex_Literal(Unit[0]) or Regex_Operator(Unit[0]) or Regex_Set(Unit) or Regex_Escape_Term(Unit)

def Regex_Literal(Unit):
    return Unit.isalpha() or Unit.isdigit() or Unit in ' :/'


def Regex_Alternate(Unit):
    return Regex_Alt_Open(Unit[0]) and Regex_Alt_Close(Unit[-1])

def Regex_Set(Unit):
    return Regex_Operator(Unit[0]) and Regex_Operator(Unit[-1])

def Regex_Escape(Unit):
    if Unit == '\\':
        return True
    else:
        return False

def Regex_Alt_Open(Unit):
    if Unit == '(':
        return True
    else:
        return False

def Regex_Alt_Close(Unit):
    if Unit == ')':
        return True
    else:
        return False

def Regex_Star2(Regex, string, Match_Len):
    return Regex_Mulitmatch(Regex, string, Match_Len, None, None)

def Regex_Plus(Regex, string, Match_Len):
    return Regex_Mulitmatch(Regex, string, Match_Len, 1, None)


def Regex_Question(Regex, string, Match_Len):
    return Regex_Mulitmatch(Regex, string, Match_Len, 0, 1)

def Regex_Questionmark(Unit):
    if Unit == '?':
        return True
    else:
        return False
    

def Regex_Star(Unit):
    if Unit == '*':
        return True
    else:
        return False
    
def Regex_Endsymbol(Unit):
    if Unit == '$':
        return True
    else:
        return False


def Regex_SeperateSet(Set_Head):
    Set_Inside = Set_Head[1:-1]
    Set_Terms = list(Set_Inside)
    return Set_Terms


def Regex_SeperateAlternate(Regex):
    return Regex[1:-1].split('|')


def Regex_Split(Regex):
    Head = None
    Operator = None
    Rest = None
    Last_Regex_Pos = 0

    if Regex_Operator(Regex[0]):
        Last_Regex_Pos = Regex.find(']') + 1
        Head = Regex[:Last_Regex_Pos]

    elif Regex_Alt_Open(Regex[0]):
        Last_Regex_Pos = Regex.find(')') + 1
        Head = Regex[:Last_Regex_Pos]

    elif Regex_Escape(Regex[0]):
        Last_Regex_Pos += 2
        Head = Regex[:2]

    else:
        Last_Regex_Pos = 1
        Head = Regex[0]


    if Last_Regex_Pos < len(Regex) and Regex_Operator(Regex[Last_Regex_Pos]):
        Operator = Regex[Last_Regex_Pos]
        Last_Regex_Pos += 1

    Rest = Regex[Last_Regex_Pos:]

    return Head, Operator, Rest

def Regex_Match_Unit(Regex, string):
    Head, Operator, Rest = Regex_Split(Regex)

    if len(string) == 0:
        return False
    
    if Regex_Literal(Head):
        return Regex[0] == string[0]
   
    elif Regex_Operator(Head):
        return True
    
    elif Regex_Escape_Term(Head):
        if Head == '\\a':
            return string[0].isalpha()
        elif Head == '\\d':
            return string[0].isdigit()
        else:
            return False
        
    elif Regex_Set(Head):
        Set_Terms = Regex_SeperateSet(Head)
        return string[0] in Set_Terms

    return False


def Regex_Mulitmatch(Regex, string, Match_Len, Min_Match_Len=None, Max_Match_Len=None):
    Head, Operator, Rest = Regex_Split(Regex)

    if not Min_Match_Len:
        Min_Match_Len = 0
        
    SubMatch_Len = -1

    while not Max_Match_Len or (SubMatch_Len < Max_Match_Len):
        SubRegex_Matched, SubRegex_Len = Regex_Match_Expr(
            (Head * (SubMatch_Len + 1)), string, Match_Len
        )
        if SubRegex_Matched:
            SubMatch_Len += 1
        else:
            break

    while SubMatch_Len >= Min_Match_Len:
        Matched, New_Match_Length = Regex_Match_Expr(
            (Head * SubMatch_Len) + Rest, string, Match_Len
        )
        if Matched:
            return Matched, New_Match_Length
        SubMatch_Len -= 1
        
    return False, None




def Regex_Match_Alternate(Regex, string, Match_Len):
    Head, Operator, Rest = Regex_Split(Regex)
    Chars = Regex_SeperateAlternate(Head)

    for Char in Chars:
        Matched, New_Match_Len = Regex_Match_Expr(
            Char + Rest, string, Match_Len
        )
        if Matched:
            return [Matched, New_Match_Len]
    return [False, None]


def Regex_Match_Expr(Regex, string, Match_Len=0):
    if len(Regex) == 0:
        return [True, Match_Len]
    
    elif Regex_Endsymbol(Regex[0]):
        if len(string) == 0:
            return True, Match_Len
        else:
            return False, None

    Head, Operator, Rest = Regex_Split(Regex)

    if Regex_Star(Operator):
        return Regex_Star2(Regex, string, Match_Len)
    
    elif Regex_Operator(Operator):
        return Regex_Plus(Regex, string, Match_Len)
    
    elif Regex_Questionmark(Operator):
        return Regex_Question(Regex, string, Match_Len)
    
    elif Regex_Alternate(Head):
        return Regex_Match_Alternate(Regex, string, Match_Len)
    
    elif Regex_Unit(Head):
        if Regex_Match_Unit(Regex, string):
            return Regex_Match_Expr(Rest, string[1:], Match_Len + 1)
        
    else:
        print(f'Unknown token in Regex {Regex}.')

    return False, None

def Regex_Match(Regex, string):
    Match_Index = 0
    Matched = False
    if Regex_Operator(Regex[0]):    
        Max_Match_Index = 0
        Regex = Regex[1:]
    else:
        Max_Match_Index = len(string) - 1
    while not Matched and Match_Index <= Max_Match_Index:
        Cur_pos_val = string[Match_Index]                                                 # used for debugging
        Matched, Match_len = Regex_Match_Expr(Regex, string[Match_Index:])
        if Matched:
            return Matched, Match_Index, Match_len
        Match_Index += 1
    return False, None, None



def main():
    print("Main is running")
    print()

    Arr_Regex =      ['abc'      , 'ab*c'        , 'a+bc'                , '(a|b)de', '\\a+'                         ,'^abc'                      ]
    Arr_Regex_test = ['hello abc', 'hello abbc'  , 'hello world aaabc'   , 'ade'    ,  'ismith30@student.gsu.edu'    ,'abc hello world abc'       ]

    for i in range(len(Arr_Regex)):
        print(f"Test Case: {i + 1}")
        Regex = Arr_Regex[i]
        string = Arr_Regex_test[i]

        Matched, Match_Index, Match_Len  = Regex_Match(Regex, string)
        if Matched:
            print(f'Match_Expr({Regex}, {string}) = {string[Match_Index:Match_Index + Match_Len]}')
        
        else:
            print(f'Match_Expr({Regex}, {string}) = False')

        print("***********************************************************************")
        print("***********************************************************************")


def main2():
    print("Main2 is running!!!")
    print()
    Regex = 'abc$'
    string = 'hello world abc'

    Matched, Match_Index, Match_Len  = Regex_Match(Regex, string)

    if Matched:
        print(f'Match_Expr({Regex}, {string}) = {string[Match_Index:Match_Index + Match_Len]}')
    
    else:
        print(f'Match_Expr({Regex}, {string}) = False')

    print("***********************************************************************")
    print("***********************************************************************")


main()


############## Test Cases #######################
'''
Case 1:             Basic Regex example
Regex = 'abc'
string = 'hello abc'

Case 2:
Regex = 'ab*c'       Basic Regex using 
string = 'hello ac'
string = 'hello abbc'
string = 'hello abbbbbbbbbbbbbbbbbc'

Case 3:             using the plus operator, look into later.
Regex = 'a+bc'
string = 'bc'
string = 'abc'
string = 'aabc'

Case 4:             Basic Regex using the | operator
Regex = '(a|b)de'
string = 'ade'
string = 'bde'
string = 'cde'

Case 5:             Regex using the escape char \\a. this should capture all letters until a non-letter is hit.
Regex = '\\a+'
string = 'ismith30@student.gsu.edu'

Case 6:             Basic Regex using the ^ character. This indicates that the given string must start with the expression.
Regex = '^abc'
string = 'abc hello world'
string = 'hello world abc'

Case 7:             Basic Regex Using the $ character. This indicates that the given string must end with the expression.  work on later
Regex = 'abc$'
string = 'abc hello world'
string = 'hello world abc'

Case 8:             Some more complex regexs

Regex = 'ab*cde+fg' 
string = 'acdeeeeeefg'
string = 'acdfg'

Regex = '(a|b)*cd\\a+'
string = 'bbbcdefgg' 
string = 'abacdefzyx'
string = 'abbcdeeeeefffffffkkkkllll'


Regex = '^(a|b|c)*def\\d+'
string = 'adef123'
string = 'cbadef1337' 
string = 'def123' 

'''