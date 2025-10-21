import pandas as pd
from datetime import datetime
# import NEW_gap_9_2025
# import GAP_INT_v2
# import GAP_scout_INTv2
import unicodedata
import re, unicodedata


# need to test each individual function first. once they're clear, make a note and move on to the next one
# order: app int - scout int - gap app - gap int - new gap app - new gap int
# once all the functions are checked, move them into a different file, import them here (with the files) and run them
# save as variables, export as csv

today = datetime.today().strftime('%Y-%m-%d')

# scout = pd.read_csv("gapscout92925.csv")
# app = pd.read_csv("gapapp92925.csv")
file_app_int = pd.read_csv(f"JAR_{today}.csv")
file_scout_int = pd.read_csv(f"scout_{today}.csv")


# cleared
def application_interivew(df):
    df["date_created"] = pd.to_datetime(df["date_created"], errors='coerce')

    # Sort for consistent grouping
    df = df.sort_values(by=["job_application_id", "resume_id", "date_created"])

    def normalize_text(text):
        if pd.isna(text):
            return ""
        # Normalize Unicode (fix full-width vs half-width, etc.)
        text = unicodedata.normalize("NFKC", str(text))
        # Strip leading/trailing whitespace/newlines
        return text.strip()

    # !!!!new keywords and all changed to lowercase
    salutation_pattern = r"面接|来社|カジュアル|面談|カジュアル面談|interview|speak with you|speaking with you|invitation|Zoomのインビテーション|online chat|meeting|Zoomリンク|お時間になりましたら|Zoom ミーティング|パスコード:|先ほどTeams|https://teams.microsoft.com|下記日時|当日|日時"

    # maybe adding in the days of the week up top will give a better result?
    # keyword_pattern = r"当日|面談日時|開始|面接日||\(月\)|\(火\)|\(水\)|\(木\)|\(金\)|confirmed|date:|time:|パスコード|meeting id|ミーティング"
    keyword_pattern = r"面接日|面談日時|当日|開始|confirmed|date:|time:|meeting id|ミーティングid|ミーティング|招待メール|meeting link|お会いできる|ビデオ通話のリンク|招待メール|Googleカレンダー|面接中|面接用url|設定いたしました|Google invitation|confirmed|お時間になりましたら|Google Meet|楽しみに|パスコード:|send you an invitation|https://meet.google.com|ご参加頂けますと|Teamsのリンク|お越し|リンク|場所：|会場"
    # change - took out 希望
    exclude_pattern = r"candidate|applicant|sir|madam|sender|候補者|滅失|日程調整|登録会日程|候補日|ご都合のよい|ご都合の良い|ご都合が良い|自動送信|ご都合良い|提出締切り|ご都合いかがでしょうか|https://outlook.office365.com/owa/calendar|平日|ご都合がいい日|登録日程|面談希望日|HireRight/J.Screen -|〇|https://jac|面接可能な日程|面接にお越し頂く際は|日程候補|日時候補|誠に残念ながら|、残念ながら|ご希望にそえない|https://itsumen.net/user|可能な日時をご指定"


    def process_group(group):
        group = group.reset_index(drop=True)
        
        total_messages = len(group)
        match_index = None
        
        # for idx, row in group.iterrows():
        #     body = str(row['body']).lower()

        for idx, row in group.iterrows():
            body = str(row['body'])
            
            has_salutation = pd.notnull(body) and bool(pd.Series([body]).str.contains(salutation_pattern, case=False, regex=True).iloc[0])
            has_keyword = pd.notnull(body) and bool(pd.Series([body]).str.contains(keyword_pattern, case=False, regex=True).iloc[0])
            has_candidate = pd.notnull(body) and bool(pd.Series([body]).str.contains(exclude_pattern, case=False, regex=True).iloc[0])
            
            # change depending on if you want good app or just any messae sent by company:
            # add and has_keyword for good app filtering. leave out for all messages
            if has_salutation and has_keyword and not has_candidate:
                match_index = idx
                break

        if match_index is not None:
            matched_row = group.loc[match_index].copy()
            matched_row["messages_until_keyword"] = match_index + 1
            return matched_row
        else:
            return None  # No valid message found, exclude this group


    grouped = df.groupby(["job_application_id", "resume_id"])
    results = grouped.apply(process_group)

    results["Direct"] = 0

    for idx, row in results.iterrows():
        if row["employer_type"] == 1.0:
            results.loc[idx, "Direct"] = 1

    final_df = results.dropna(how='any').reset_index(drop=True)
    final_df["type"] = "Application"

    # add body later when investigation is finished
    final = final_df.drop(columns=[ "employer_response", "messages_until_keyword", "employer_type"])

    # final.to_csv(f"test_int_filtered.csv", index=False)

    final_by_month = final.groupby

    print(final)
    return final

# cleared
def scout_interview(df):
    df["date_created"] = pd.to_datetime(df["date_created"], errors='coerce')


    df = df.sort_values(by=["resume_contact_id", "resume_id", "date_created"])

    def normalize_text(text):
        if pd.isna(text):
            return ""
        # Normalize Unicode (fix full-width vs half-width, etc.)
        text = unicodedata.normalize("NFKC", str(text))
        # Strip leading/trailing whitespace/newlines
        return text.strip()


    salutation_pattern = r"面接|来社|カジュアル|面談|カジュアル面談|interview|speak with you|speaking with you|invitation|Zoomのインビテーション|online chat|meeting|Zoomリンク|お時間になりましたら|Zoom ミーティング|パスコード:|先ほどTeams|https://teams.microsoft.com|下記日時|当日|日時"

    # maybe adding in the days of the week up top will give a better result?
    # keyword_pattern = r"当日|面談日時|開始|面接日||\(月\)|\(火\)|\(水\)|\(木\)|\(金\)|confirmed|date:|time:|パスコード|meeting id|ミーティング"
    keyword_pattern = r"面接日|面談日時|当日|開始|confirmed|date:|time:|meeting id|ミーティングid|ミーティング|招待メール|meeting link|お会いできる|ビデオ通話のリンク|招待メール|Googleカレンダー|面接中|面接用url|設定いたしました|Google invitation|confirmed|お時間になりましたら|Google Meet|楽しみに|パスコード:|send you an invitation|https://meet.google.com|ご参加頂けますと|Teamsのリンク|お越し|リンク|場所：|会場"
    # change - took out 希望
    exclude_pattern = r"candidate|applicant|sir|madam|sender|候補者|滅失|日程調整|登録会日程|候補日|ご都合のよい|ご都合の良い|ご都合が良い|自動送信|ご都合良い|提出締切り|ご都合いかがでしょうか|https://outlook.office365.com/owa/calendar|平日|ご都合がいい日|登録日程|面談希望日|HireRight/J.Screen -|〇|https://jac|面接可能な日程|面接にお越し頂く際は|日程候補|日時候補|誠に残念ながら|、残念ながら|ご希望にそえない|https://itsumen.net/user|可能な日時をご指定"

    def process_group(group):
        group = group.reset_index(drop=True)
        
        total_messages = len(group)
        match_index = None
        
        for idx, row in group.iterrows():
            body = str(row['response'])
            
            has_salutation = pd.notnull(body) and bool(pd.Series([body]).str.contains(salutation_pattern, case=False, regex=True).iloc[0])
            has_keyword = pd.notnull(body) and bool(pd.Series([body]).str.contains(keyword_pattern, case=False, regex=True).iloc[0])
            has_candidate = pd.notnull(body) and bool(pd.Series([body]).str.contains(exclude_pattern, case=False, regex=True).iloc[0])
            
            # change depending on if you want good app or just any messae sent by company:
            # add and has_keyword for good app filtering. leave out for all messages
            if has_salutation and has_keyword and not has_candidate:
                match_index = idx
                break

        if match_index is not None:
            matched_row = group.loc[match_index].copy()
            matched_row["messages_until_keyword"] = match_index + 1
            return matched_row
        else:
            return None  # No valid message found, exclude this group
        

    # Apply the function to each group
    grouped = df.groupby(["resume_contact_id", "resume_id"])
    results = grouped.apply(process_group)

    results["Direct"] = 0

    for idx, row in results.iterrows():
        if row["employer_type"] == 1.0:
            results.loc[idx, "Direct"] = 1

    # Drop empty groups and reset index
    final_df = results.dropna(how='any').reset_index(drop=True)
    final_df["type"] = "Scout"

    # final = final_df.drop(columns=["response", "employer"])
    final = final_df.drop(columns=["employer", "messages_until_keyword", "employer_type"])

    # May need to save as UTF-8 for Zoho. Former file_scout_intname "client_message_for_unique_divID.csv"
    # final.to_csv(f"{file_scout_int}_int_filtered.csv", index=False)
    
    print(final)
    print(f"Total unique application/resume pairs: {len(final)}")
    return final


# cleared
def application_interview_request(df):
    df["date_created"] = pd.to_datetime(df["date_created"], errors='coerce')

# Sort for consistent grouping
    df = df.sort_values(by=["job_application_id", "resume_id", "date_created"])

    # Define salutation, keyword, and exclusion patterns
    salutation_pattern = r"Dear|様|Hello|Hi |さま|Sama"
    keyword_pattern = r"面接|来社|当日|カジュアル|面談|interview|Monday|Tuesday|Wednesday|Thursday|Friday|\(月\)|\(火\)|\(水\)|\(木\)|\(金\)|\（月\）|\（火\）|\（水\）|\（木\）|\（金\）|本日|曜日|meeting|平日|来週|以降"
    exclude_pattern = r"candidate|applicant|sir|madam|sender|候補者|滅失"

    # Function to process each (job_application_id, resume_id) group
    # This will look through messages until they become good apps, and then return the date/time from when they are considered to be GA
    def process_group(group):
        group = group.reset_index(drop=True)
        
        total_messages = len(group)
        match_index = None
        
        for idx, row in group.iterrows():
            body = str(row['body']).lower()
            
            has_salutation = pd.notnull(body) and bool(pd.Series([body]).str.contains(salutation_pattern, case=False, regex=True).iloc[0])
            has_keyword = pd.notnull(body) and bool(pd.Series([body]).str.contains(keyword_pattern, case=False, regex=True).iloc[0])
            has_candidate = pd.notnull(body) and bool(pd.Series([body]).str.contains(exclude_pattern, case=False, regex=True).iloc[0])
            
            # change depending on if you want good app or just any messae sent by company:
            # add and has_keyword for good app filtering. leave out for all messages
            if has_salutation and has_keyword and not has_candidate:
                match_index = idx
                break

        if match_index is not None:
            matched_row = group.loc[match_index].copy()
            matched_row["messages_until_keyword"] = match_index + 1
            return matched_row
        else:
            return None  # No valid message found, exclude this group

    # Apply the function to each group
    grouped = df.groupby(["job_application_id", "resume_id"])
    results = grouped.apply(process_group)

    results["Direct"] = 0

    for idx, row in results.iterrows():
        if row["employer_type"] == 1.0:
            results.loc[idx, "Direct"] = 1

    # Drop empty groups and reset index
    final_df = results.dropna(how='any').reset_index(drop=True)
    final_df["type"] = "Application"

    # switch between the two for date formatting
    # final_df["date_created"] = final_df["date_created"].dt.strftime("%Y/%m/%d")
    # final_df["date_created"] = pd.to_datetime(final_df["date_created"], format="%Y/%m/%d")

    # added to exclude message for readability

    # print(df.columns())

    final = final_df.drop(columns=["body","employer_response", "messages_until_keyword", "employer_type"])


    # final.to_csv(f"{file_app}_filtered.csv", index=False)
    print(final)
    print(f"Total unique application/resume pairs: {len(final)}")
    return final


# cleared
def scout_interview_request(df):
    df["date_created"] = pd.to_datetime(df["date_created"], errors='coerce')

# Sort for consistent grouping
    df = df.sort_values(by=["resume_contact_id", "resume_id", "date_created"])

    # Define salutation, keyword, and exclusion patterns
    # Maybe put day kanji in brackets to solve issue?
    salutation_pattern = r"Dear|様|Hello|Hi |さま|Sama"
    keyword_pattern = r"面接|来社|当日|カジュアル|面談|interview|Monday|Tuesday|Wednesday|Thursday|Friday|\(月\)|\(火\)|\(水\)|\(木\)|\(金\)|\（月\）|\（火\）|\（水\）|\（木\）|\（金\）|本日|曜日|meeting|平日|来週|以降"
    exclude_pattern = r"candidate|applicant|sir|madam|sender|候補者|滅失"

    # Function to process each (job_application_id, resume_id) group
    # This will look through messages until they become good apps, and then return the date/time from when they are considered to be GA
    def process_group(group):
        group = group.reset_index(drop=True)
        
        total_messages = len(group)
        match_index = None
        
        for idx, row in group.iterrows():
            body = str(row['response']).lower()
            
            has_salutation = pd.notnull(body) and bool(pd.Series([body]).str.contains(salutation_pattern, case=False, regex=True).iloc[0])
            has_keyword = pd.notnull(body) and bool(pd.Series([body]).str.contains(keyword_pattern, case=False, regex=True).iloc[0])
            has_candidate = pd.notnull(body) and bool(pd.Series([body]).str.contains(exclude_pattern, case=False, regex=True).iloc[0])
            
            # change depending on if you want good app or just any messae sent by company:
            # add and has_keyword for good app filtering. leave out for all messages
            if has_salutation and has_keyword and not has_candidate:
                match_index = idx
                break

        if match_index is not None:
            matched_row = group.loc[match_index].copy()
            matched_row["messages_until_keyword"] = match_index + 1
            return matched_row
        else:
            return None  # No valid message found, exclude this group
        

    # Apply the function to each group
    grouped = df.groupby(["resume_contact_id", "resume_id"])
    results = grouped.apply(process_group)

    results["Direct"] = 0

    for idx, row in results.iterrows():
        if row["employer_type"] == 1.0:
            results.loc[idx, "Direct"] = 1

    # Drop empty groups and reset index
    final_df = results.dropna(how='any').reset_index(drop=True)
    final_df["type"] = "Scout"


    # changed to see content of messages
    final = final_df.drop(columns=["response", "employer", "messages_until_keyword", "employer_type"])
    # final = final_df.drop(columns=["employer", "employer_type"])

    # May need to save as UTF-8 for Zoho. Former file_scoutname "client_message_for_unique_divID.csv"
    # as of 8/25 this has been changed to messages from the clients, not the candidates
    # final.to_csv(f"{file_scout}_filtered.csv", index=False)
    print(final)
    print(f"Total unique application/resume pairs: {len(final)}")
    return final



app_interview_data = application_interivew(file_app_int)
scout_interview_data = scout_interview(file_scout_int)
app_int_request = application_interview_request(file_app_int)
scout_int_request = scout_interview_request(file_scout_int)


# proper filenames
app_interview_data.to_csv(f"app_int_{today}.csv", index=False)
scout_interview_data.to_csv(f"scout_int_{today}.csv", index=False)
app_int_request.to_csv(f"app_int_request_{today}.csv", index=False)
scout_int_request.to_csv(f"scout_int_request_{today}.csv", index=False)
